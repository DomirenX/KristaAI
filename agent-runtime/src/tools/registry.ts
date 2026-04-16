import type { ModelToolDefinition } from '../models/llm.js';
import type { Tool } from './tool.js';

export class ToolRegistry {
  private tools = new Map<string, Tool>();

  register(tool: Tool) {
    this.tools.set(tool.name, tool);
  }

  get(name: string): Tool | undefined {
    return this.tools.get(name);
  }

  list(): Tool[] {
    return [...this.tools.values()];
  }

  toModelTools(): ModelToolDefinition[] {
    return this.list()
      .filter((tool) => tool.inputSchema !== undefined)
      .map((tool) => ({
        name: tool.name,
        description: tool.description,
        inputSchema: tool.inputSchema as Record<string, unknown>,
      }));
  }
}