/**
 * API Type Definitions
 * Matches backend Pydantic schemas exactly
 */

export interface ChatRequest {
  message: string;
  model?: string;
  temperature?: number;
  system_prompt?: string;
}

export interface ChatResponse {
  success: boolean;
  model: string;
  response: string;
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

export interface HealthResponse {
  status: 'healthy' | 'degraded' | 'unhealthy';
  service: string;
  version: string;
  environment: string;
}

export interface LLMHealthResponse {
  status: 'healthy' | 'unhealthy';
  service: string;
  model: string;
  available_models: string[];
  latency_ms: number | null;
  error: string | null;
}

export interface ApiError {
  success: false;
  error: {
    code: string;
    message: string;
    details: Record<string, unknown>;
  };
}

export type ChatMessageRole = 'user' | 'assistant' | 'system';

export interface ChatMessage {
  id: string;
  role: ChatMessageRole;
  content: string;
  timestamp: Date;
  model?: string;
  usage?: ChatResponse['usage'];
}