import { useRef, useState } from "react";
import type { EscalationRecord, EscalationStatus } from "../types/chat";
import {
  approveEscalation,
  cancelEscalation,
  getEscalation,
} from "../services/chatApi";
interface Props {
  escalation: EscalationRecord;
  sessionId: string;
  onUpdate: (record: EscalationRecord) => void;
  disabled?: boolean;
}
const labels: Record<EscalationStatus, string> = {
  pending_approval: "Awaiting your approval",
  approved: "Approved — awaiting execution",
  sending: "Sending support email",
  sent: "Support email accepted by SMTP server",
  cancelled: "Escalation cancelled",
  failed: "Email execution failed",
  unknown: "Email delivery outcome is uncertain",
};
export default function EscalationCard({
  escalation,
  sessionId,
  onUpdate,
  disabled = false,
}: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [uncertain, setUncertain] = useState(false);
  const busy = useRef(false);
  const { request, status, escalation_id: id } = escalation;
  async function act(action: "approve" | "cancel" | "refresh") {
    if (busy.current || disabled) return;
    busy.current = true;
    setLoading(true);
    setError("");
    try {
      const fn =
        action === "approve"
          ? approveEscalation
          : action === "cancel"
            ? cancelEscalation
            : getEscalation;
      onUpdate(await fn(id, sessionId));
      setUncertain(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed.");
      setUncertain(true);
    } finally {
      busy.current = false;
      setLoading(false);
    }
  }
  return (
    <div className="escalation-card">
      <h4>Support escalation</h4>
      <div className="escalation-details">
        <p>
          <strong>Name:</strong> {request.customer_name}
        </p>
        <p>
          <strong>Email:</strong> {request.customer_email}
        </p>
        <p>
          <strong>Category:</strong> {request.category.replace(/_/g, " ")}
        </p>
        <p>
          <strong>Summary:</strong> {request.issue_summary}
        </p>
        <p>
          <strong>Description:</strong> {request.issue_description}
        </p>
      </div>
      <div className={`escalation-status ${status}`} role="status">
        {labels[status]}
      </div>
      {error && (
        <p className="chat-error" role="alert">
          {error}
        </p>
      )}
      {!uncertain &&
        (status === "pending_approval" || status === "approved") && (
          <>
            <p className="approval-note">
              Review these details before sending the support email.
            </p>
            <div className="escalation-actions">
              {status === "pending_approval" && (
                <button
                  type="button"
                  className="cancel-button"
                  disabled={loading || disabled}
                  onClick={() => void act("cancel")}
                >
                  Cancel
                </button>
              )}
              <button
                type="button"
                className="approve-button"
                disabled={loading || disabled}
                onClick={() => void act("approve")}
              >
                {loading ? "Processing..." : "Approve & send"}
              </button>
            </div>
          </>
        )}
      {(uncertain || ["sending", "approved", "unknown"].includes(status)) && (
        <button
          type="button"
          disabled={loading || disabled}
          onClick={() => void act("refresh")}
        >
          Refresh status
        </button>
      )}
    </div>
  );
}
