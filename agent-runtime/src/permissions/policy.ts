export type PermissionDecision = 'allow' | 'ask' | 'deny';

export interface PermissionPolicy {
  check(toolName: string, input: unknown): Promise<PermissionDecision>;
}

export class BasicPermissionPolicy implements PermissionPolicy {
  async check(toolName: string, _input: unknown): Promise<PermissionDecision> {
    if (toolName === 'bash') return 'ask';
    if (toolName === 'write_file') return 'ask';
    if (toolName === 'edit_file') return 'ask';
    return 'allow';
  }
}