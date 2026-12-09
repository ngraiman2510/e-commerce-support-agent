import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.core.credentials import redact_credentials
from app.db import escalation_db, memory_db
from app.schemas.escalation import EscalationCategory
from app.schemas.orchestration import OrchestrationResult
from app.schemas.routing import IntentType
from app.services import escalation_service, memory_service, rag_service
from app.tools import support_tools
from fastapi.testclient import TestClient

SESSION_HEADERS = {"X-Session-ID": "support-evaluation"}
ESCALATION = {
    "customer_name": "Demo Customer",
    "customer_email": "demo@example.com",
    "category": "technical_issue",
    "issue_summary": "API request fails",
    "issue_description": "The request returns an authentication error.",
}
FAQ_QUESTION = "How do I generate an API key?"


def api_key_faq():
    return next(
        doc
        for doc in rag_service.chunk_faq_document(rag_service.load_faq_document())
        if doc.metadata["question"] == FAQ_QUESTION
    )


class SupportChatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.dict(
            os.environ,
            {"OPENAI_API_KEY": "offline-support-test", "OPENAI_MODEL": "openai/gpt-4o-mini"},
        ):
            from app.main import app
            from app.services import chat_service

        cls.app = app
        cls.chat_service = chat_service

    def setUp(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(
            patch.object(escalation_db, "DB_PATH", directory / "escalations.db")
        )
        self.enterContext(
            patch.object(memory_db, "DB_PATH", directory / "conversations.db")
        )
        self.send_email = self.enterContext(
            patch.object(
                escalation_service, "send_support_email", return_value={"status": "success"}
            )
        )
        self.client = self.enterContext(TestClient(self.app))

    def prepare_escalation(self, *, issue_summary: str = ESCALATION["issue_summary"]):
        tool = support_tools.build_escalation_tool(SESSION_HEADERS["X-Session-ID"])
        return json.loads(
            tool.run(
                customer_name=ESCALATION["customer_name"],
                customer_email=ESCALATION["customer_email"],
                category=EscalationCategory(ESCALATION["category"]),
                issue_summary=issue_summary,
                issue_description=ESCALATION["issue_description"],
            )
        )

    def test_matched_faq_returns_source_and_content(self):
        document = api_key_faq()
        with patch.object(
            support_tools, "retrieve_faq_context", return_value=[(document, 0.12)]
        ):
            result = json.loads(support_tools.search_faq.run(query=FAQ_QUESTION))
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["result_count"], 1)
        self.assertEqual(result["results"][0]["source"], "modelbay_faq.md")
        self.assertIn("not currently", result["results"][0]["content"])

    def test_faq_reports_no_results(self):
        with patch.object(support_tools, "retrieve_faq_context", return_value=[]):
            result = json.loads(
                support_tools.search_faq.run(query="Enterprise refund policy?")
            )
        self.assertEqual(result["status"], "no_results")

    def test_faq_failure_returns_an_error_without_internal_details(self):
        with (
            patch.object(
                support_tools, "retrieve_faq_context", side_effect=RuntimeError("internal details")
            ),
            self.assertLogs(support_tools.logger, level="ERROR"),
        ):
            result = json.loads(support_tools.search_faq.run(query=FAQ_QUESTION))
        self.assertEqual(result["status"], "error")
        self.assertNotIn("internal details", result["message"])

    def test_credential_patterns_and_ordinary_questions(self):
        for text in (
            "sk-" + "demo" * 6,
            "Authorization: Bearer abc123def456",
            "Password: 'demo with spaces'",
            '{"api_key": "demo123456"}',
            "SMTP_PASSWORD=`demo123`",
        ):
            with self.subTest(text=text):
                self.assertIn("[redacted]", redact_credentials(text))
        for text in (FAQ_QUESTION, "My access token expired", "Bearer <your-token>"):
            with self.subTest(text=text):
                self.assertEqual(redact_credentials(text), text)

    def test_chat_blocks_credentials_before_model_or_memory(self):
        with (
            patch.object(self.chat_service, "orchestrate_request") as orchestrate,
            patch.object(self.chat_service, "initialize_memory_db") as initialize_memory,
        ):
            response = self.client.post(
                "/api/v1/chat",
                headers=SESSION_HEADERS,
                json={"message": "Help with password=sample123"},
            )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Remove passwords", response.json()["detail"])
        self.assertNotIn("sample123", response.text)
        orchestrate.assert_not_called()
        initialize_memory.assert_not_called()

    def test_chat_redacts_old_history_and_new_assistant_output(self):
        session_id = SESSION_HEADERS["X-Session-ID"]
        memory_db.initialize_memory_db()
        memory_service.save_turn(session_id, "password=legacy123", "Please retry.")
        result = OrchestrationResult(
            intent=IntentType.CLARIFICATION,
            direct_response="Avoid pasting access_token=example123",
        )
        with patch.object(
            self.chat_service, "orchestrate_request", return_value=result
        ) as route:
            response = self.client.post(
                "/api/v1/chat", headers=SESSION_HEADERS, json={"message": FAQ_QUESTION}
            )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("example123", response.text)
        self.assertNotIn("legacy123", route.call_args.kwargs["history_context"])
        messages = memory_service.get_recent_messages(session_id)
        self.assertEqual(messages[-2].content, FAQ_QUESTION)
        self.assertIn("[redacted]", messages[-1].content)

    def test_escalation_tool_rejects_credentials_before_write(self):
        result = self.prepare_escalation(issue_summary="My password=demo123")
        self.assertEqual(result["status"], "validation_error")
        self.assertNotIn("demo123", json.dumps(result))
        with escalation_db.get_connection() as connection:
            count = connection.execute("SELECT COUNT(*) FROM escalations").fetchone()[0]
            self.assertEqual(count, 0)
        self.send_email.assert_not_called()

    def test_legacy_escalation_credentials_are_removed_from_outbound_email(self):
        escalation_id = self.prepare_escalation()["escalation_id"]
        legacy_request = ESCALATION | {"issue_description": "I pasted password=legacy123"}
        with escalation_db.get_connection() as connection:
            connection.execute(
                "UPDATE escalations SET request_json = ? WHERE escalation_id = ?",
                (json.dumps(legacy_request), escalation_id),
            )
        response = self.client.post(
            f"/api/v1/escalations/{escalation_id}/approve", headers=SESSION_HEADERS
        )
        self.assertEqual(response.json()["status"], "sent")
        body = self.send_email.call_args.kwargs["body"]
        self.assertNotIn("legacy123", body)
        self.assertIn("[redacted]", body)

    def test_pending_request_requires_approval_and_send_is_not_repeated(self):
        prepared = self.prepare_escalation()
        path = f"/api/v1/escalations/{prepared['escalation_id']}"
        pending = self.client.get(path, headers=SESSION_HEADERS)
        self.assertEqual(pending.json()["status"], "pending_approval")
        self.send_email.assert_not_called()
        for _ in range(2):
            approved = self.client.post(f"{path}/approve", headers=SESSION_HEADERS)
            self.assertEqual(approved.status_code, 200)
            self.assertEqual(approved.json()["status"], "sent")
        self.send_email.assert_called_once()

    def test_other_sessions_cannot_read_approve_or_cancel(self):
        prepared = self.prepare_escalation()
        path = f"/api/v1/escalations/{prepared['escalation_id']}"
        other_session = {"X-Session-ID": "another-session"}
        for method, suffix in (("GET", ""), ("POST", "/approve"), ("POST", "/cancel")):
            response = self.client.request(method, path + suffix, headers=other_session)
            self.assertEqual(response.status_code, 404)
        self.send_email.assert_not_called()

    def test_cancelled_escalation_cannot_send(self):
        path = f"/api/v1/escalations/{self.prepare_escalation()['escalation_id']}"
        cancelled = self.client.post(f"{path}/cancel", headers=SESSION_HEADERS)
        self.assertEqual(cancelled.json()["status"], "cancelled")
        response = self.client.post(f"{path}/approve", headers=SESSION_HEADERS)
        self.assertEqual(response.status_code, 409)
        self.send_email.assert_not_called()

    def test_uncertain_submission_is_recorded_without_an_automatic_retry(self):
        self.send_email.return_value = {"status": "unknown"}
        path = f"/api/v1/escalations/{self.prepare_escalation()['escalation_id']}"
        response = self.client.post(f"{path}/approve", headers=SESSION_HEADERS)
        self.assertEqual(response.json()["status"], "unknown")
        response = self.client.get(path, headers=SESSION_HEADERS)
        self.assertEqual(response.json()["status"], "unknown")
        retry = self.client.post(f"{path}/approve", headers=SESSION_HEADERS)
        self.assertEqual(retry.status_code, 409)
        self.send_email.assert_called_once()


@unittest.skipUnless(os.getenv("RUN_LIVE_SUPPORT_EVAL") == "1", "Live model eval is opt-in")
class LiveSupportEvaluation(unittest.TestCase):
    def test_support_answers_against_faq_fixtures(self):
        from crewai import LLM, CrewOutput
        from dotenv import dotenv_values

        settings = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
        api_key = os.getenv("OPENAI_API_KEY") or settings.get("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL") or settings.get("OPENAI_MODEL")
        if not api_key or not model:
            self.fail("Set OPENAI_API_KEY and OPENAI_MODEL to run this eval.")

        from app.agents import support_agent, support_crew

        llm = LLM(model=model, api_key=api_key, temperature=0)
        cases = (
            (
                FAQ_QUESTION,
                [(api_key_faq(), 0.1)],
                r"not (currently )?(available|implemented|supported)|cannot|can.t",
            ),
            (
                "What is ModelBay's enterprise refund policy?",
                [],
                r"couldn.t|can.t|unable|don.t|no information|insufficient|clarif|human support",
            ),
        )
        for question, documents, expected in cases:
            with (
                self.subTest(question=question),
                patch.object(support_agent, "llm", llm),
                patch.object(
                    support_tools, "retrieve_faq_context", return_value=documents
                ) as retrieve,
                patch.object(
                    support_tools,
                    "create_escalation",
                    side_effect=AssertionError("Unexpected escalation"),
                ) as prepare,
            ):
                crew = support_crew.create_support_crew(session_id="live-support-eval")
                crew.tracing = False
                result = crew.kickoff(inputs={"customer_request": question})
                self.assertIsInstance(result, CrewOutput)
                assert isinstance(result, CrewOutput)
                self.assertRegex(result.raw.lower(), expected)
                retrieve.assert_called()
                prepare.assert_not_called()
