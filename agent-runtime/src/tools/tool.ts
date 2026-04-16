import type { SessionState } from '../core/session.js';
import type { PermissionPolicy } from '../permissions/policy.js';

export interface ToolContext {
  session: SessionState;
  permissionPolicy: PermissionPolicy;
}

export interface ToolResult {
  success: boolean;
  output: string;
}

export interface Tool<Input = unknown> {
  name: string;
  description: string;
  dangerous?: boolean;
  inputSchema?: Record<string, unknown>;
  execute(input: Input, ctx: ToolContext): Promise<ToolResult>;
}