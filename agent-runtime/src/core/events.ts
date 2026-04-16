export type EngineEvent =
  | { type: 'status'; message: string }
  | { type: 'token'; text: string }
  | { type: 'tool_start'; tool: string; input: unknown }
  | { type: 'tool_result'; tool: string; result: unknown }
  | { type: 'final'; message: string }
  | { type: 'error'; error: string };