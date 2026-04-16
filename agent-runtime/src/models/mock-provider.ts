import type { LLMProvider, ModelResponse } from './llm.js';
import type { Message } from '../core/session.js';

export class MockProvider implements LLMProvider {
  async complete(messages: Message[]): Promise<ModelResponse> {
    const last = messages[messages.length - 1];
    const text = last?.content ?? '';

    if (text.startsWith('read ')) {
      return {
        type: 'tool_call',
        toolName: 'read_file',
        input: {
          path: text.slice(5).trim(),
        },
      };
    }

    if (text.startsWith('write ')) {
      const parts = text.split(' ');
      const filePath = parts[1];
      const content = parts.slice(2).join(' ');

      return {
        type: 'tool_call',
        toolName: 'write_file',
        input: {
          path: filePath,
          content,
        },
      };
    }

    if (text.startsWith('edit ')) {
      const raw = text.slice(5);
      const parts = raw.split('|||');

      if (parts.length !== 3) {
        return {
          type: 'text',
          text: 'Usage: edit <path>|||<oldText>|||<newText>',
        };
      }

      const [filePath, oldText, newText] = parts.map((s) => s.trim());

      return {
        type: 'tool_call',
        toolName: 'edit_file',
        input: {
          path: filePath,
          oldText,
          newText,
        },
      };
    }

    if (text.startsWith('bash ')) {
      return {
        type: 'tool_call',
        toolName: 'bash',
        input: {
          command: text.slice(5).trim(),
        },
      };
    }

    if (text.startsWith('glob ')) {
      return {
        type: 'tool_call',
        toolName: 'glob',
        input: {
          pattern: text.slice(5).trim(),
        },
      };
    }

    if (text.startsWith('grep ')) {
      const raw = text.slice(5);
      const parts = raw.split('|||');
      const query = parts[0]?.trim();
      const pattern = parts[1]?.trim();

      if (!query) {
        return {
          type: 'text',
          text: 'Usage: grep <query>|||<optional glob>',
        };
      }

      return {
        type: 'tool_call',
        toolName: 'grep',
        input: {
          query,
          pattern,
        },
      };
    }

    return {
      type: 'text',
      text: `Echo: ${text}`,
    };
  }
}