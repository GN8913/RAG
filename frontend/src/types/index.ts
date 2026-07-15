export interface SourceDoc {
  content: string;
  source_type: string;
  source_id: string;
  score: number;
}

export interface WorkOrderInfo {
  category: string;
  urgency: string;
  reply_draft: string;
}

export interface ChatResponse {
  answer: string;
  sources: SourceDoc[];
  confidence: number;
  intent: string;
  needs_escalation: boolean;
  work_order: WorkOrderInfo | null;
  error: string | null;
}

export interface Message {
  id: string;
  role: "user" | "ai" | "system";
  content: string;
  sources?: SourceDoc[];
  confidence?: number;
  timestamp: string;
  workOrder?: WorkOrderInfo | null;
}
