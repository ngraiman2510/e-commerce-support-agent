import json
import logging

from app.core.credentials import SensitiveCredentialError, redact_credentials
from app.schemas.escalation import EscalationCategory, EscalationRequest
from app.services.escalation_service import create_escalation
from app.services.rag_service import retrieve_faq_context
from crewai.tools import tool
from pydantic import ValidationError

logger = logging.getLogger(__name__)


@tool("Search ModelBay FAQ")
def search_faq(query: str) -> str:
    """
    Search the ModelBay customer support knowledge base
    for information relevant to the customer's question.

    Use this tool for ModelBay FAQs, API integration,
    pricing policies, troubleshooting, security guidance
    and customer support information.
    """

    query = redact_credentials(query)
    if not query.strip():
        return json.dumps(
            {"status": "error", "message": "Search query cannot be empty."}
        )

    try:
        results = retrieve_faq_context(query=query, k=3)

        if not results:
            return json.dumps(
                {"status": "no_results", "message": "No FAQ documents were retrieved."}
            )

        documents = []

        for document, score in results:
            documents.append(
                {
                    "question": document.metadata.get("question"),
                    "category": document.metadata.get("category"),
                    "source": document.metadata.get("source"),
                    "content": document.page_content,
                    "distance_score": round(float(score), 4),
                }
            )

        return json.dumps(
            {
                "status": "success",
                "query": query,
                "result_count": len(documents),
                "results": documents,
            },
            ensure_ascii=False,
        )

    except Exception:
        logger.exception("FAQ retrieval failed.")

        return json.dumps(
            {
                "status": "error",
                "message": "The FAQ knowledge base is temporarily unavailable.",
            }
        )


def build_escalation_tool(session_id: str):

    @tool("Prepare Support Escalation")
    def prepare_escalation(
        customer_name: str,
        customer_email: str,
        category: EscalationCategory,
        issue_summary: str,
        issue_description: str,
    ) -> str:
        """
        Prepare a ModelBay customer support escalation
        when an issue cannot be resolved.

        Collect the customer's name, contact email,
        issue category, summary and description before
        calling this tool.

        Only prepare an escalation when the customer
        wants human assistance.

        Never include passwords, API keys, access tokens
        or other sensitive credentials.

        This tool creates a pending escalation request.
        It does not approve the request or send an email.

        Customer approval is required through the
        application before email execution.
        """

        try:
            request = EscalationRequest(
                customer_name=customer_name,
                customer_email=customer_email,
                category=category,
                issue_summary=issue_summary,
                issue_description=issue_description,
            )

            escalation = create_escalation(session_id=session_id, request=request)

            return json.dumps(
                {
                    "status": "success",
                    "escalation_id": escalation.escalation_id,
                    "escalation_status": escalation.status.value,
                    "requires_approval": True,
                    "email_sent": False,
                    "message": (
                        "Escalation prepared successfully. "
                        "Customer approval is required."
                    ),
                }
            )

        except SensitiveCredentialError as exc:
            return json.dumps({"status": "validation_error", "message": str(exc)})

        except ValidationError as exc:
            errors = [
                {
                    "field": ".".join(str(part) for part in error["loc"]),
                    "type": error["type"],
                }
                for error in exc.errors()
            ]

            return json.dumps(
                {
                    "status": "validation_error",
                    "errors": errors,
                    "message": (
                        "Invalid escalation information. "
                        "Please correct the required fields."
                    ),
                }
            )

        except Exception as exc:
            logger.error("Escalation preparation failed: %s", type(exc).__name__)

            return json.dumps(
                {
                    "status": "error",
                    "message": (
                        "Unable to prepare the support escalation at this time."
                    ),
                }
            )

    return prepare_escalation
