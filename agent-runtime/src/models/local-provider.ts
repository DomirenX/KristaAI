import OpenAI from 'openai';
import type { Message } from '../core/session.js';
import type { LLMProvider, ModelResponse, ModelToolDefinition } from './llm.js';
import { env } from '../config/env.js';

const TOOL_CALL_RE = /(?:<tool_call>\s*)?(\w+)\s*(\{[\s\S]*?\})(?:\s*<\/tool_call>)?/gi;

export class LocalProvider implements LLMProvider {
  private client: OpenAI;

  constructor() {
    this.client = new OpenAI({
      apiKey: env.localApiKey,
      baseURL: env.localBaseUrl,
    });
  }

  private buildToolPrompt(tools: ModelToolDefinition[]): string {
    const names = tools.map((t) => t.name).join(', ');
    const lines = tools.map(
      (t) =>
        `- ${t.name}: ${t.description}\n  Аргументы: ${JSON.stringify(t.inputSchema, null, 2)}`,
    );
    return [
      'Ты имеешь доступ к инструментам: ' + names,
      ...lines,
      '',
      'Чтобы вызвать, напиши: имя_инструмента {"arg":"значение"}',
      'Например: bash {"command": "ls -la"}',
      '',
      'Не пиши "tool" перед именем. Не используй кавычки кроме как внутри JSON.',
      'Всегда вызывай инструменты для реальных действий.',
    ].join('\n');
  }

  private parseToolCall(
    text: string,
    validNames: string[],
  ): { toolName: string; input: unknown } | null {
    TOOL_CALL_RE.lastIndex = 0;
    let match: RegExpExecArray | null;

    while ((match = TOOL_CALL_RE.exec(text)) !== null) {
      const name = match[1].toLowerCase();
      if (!validNames.includes(name)) continue;

      try {
        return {
          toolName: name,
          input: JSON.parse(match[2]),
        };
      } catch {
        return {
          toolName: name,
          input: { command: match[2].trim() },
        };
      }
    }

    return null;
  }

  async complete(
    messages: Message[],
    tools?: ModelToolDefinition[],
  ): Promise<ModelResponse> {
    const injectedMessages = messages.map((m) => ({ ...m }));

    const toolNames = tools?.map((t) => t.name) ?? [];

    if (tools?.length) {
      const toolPrompt = this.buildToolPrompt(tools);
      const systemIdx = injectedMessages.findIndex((m) => m.role === 'system');
      if (systemIdx !== -1) {
        injectedMessages[systemIdx] = {
          ...injectedMessages[systemIdx],
          content: injectedMessages[systemIdx].content + '\n\n' + toolPrompt,
        };
      }
    }

    const response = await this.client.chat.completions.create({
      model: env.localModel,
      messages: injectedMessages.map((msg) => {
        const message: Record<string, string> = {
          role: msg.role,
          content: msg.content,
        };
        if (msg.name !== undefined) {
          message.name = msg.name;
        }
        return message;
      }) as any,
    });

    const text = response.choices[0]?.message?.content ?? '';

    const toolCall = this.parseToolCall(text, toolNames);
    if (toolCall) {
      return {
        type: 'tool_call',
        toolName: toolCall.toolName,
        input: toolCall.input,
      };
    }

    return { type: 'text', text };
  }
}
