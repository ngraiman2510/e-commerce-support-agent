export type EscalationStatus =
  | "pending_approval"
  | "approved"
  | "sending"
  | "sent"
  | "failed"
  | "cancelled"
  | "unknown";
export interface ChatResponse {
  status: "completed" | "partial" | "error";
  intent:
    | "single_intent"
    | "multi_intent"
    | "greeting"
    | "out_of_scope"
    | "clarification";
  message: string;
  total_tasks: number;
  completed_tasks: number;
  failed_tasks: number;
  duration_ms: number;
  pending_escalations: string[];
}
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
}
export interface EscalationRecord {
  escalation_id: string;
  status: EscalationStatus;
  request: {
    customer_name: string;
    customer_email: string;
    category: string;
    issue_summary: string;
    issue_description: string;
  };
}
