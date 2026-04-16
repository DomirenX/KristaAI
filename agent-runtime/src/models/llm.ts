import type { Message } from '../core/session.js';

export interface ModelToolDefinition {
  name: string;
  description: string;
  inputSchema?: Record<string, unknown>;
}

export type ModelResponse =
  | { type: 'text'; text: string }
  | { type: 'tool_call'; toolName: string; input: unknown };

export interface LLMProvider {
  complete(messages: Message[], tools?: ModelToolDefinition[]): Promise<ModelResponse>;
}