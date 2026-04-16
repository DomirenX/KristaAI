import OpenAI from 'openai';
import type { Message } from '../core/session.js';
import type { LLMProvider, ModelResponse } from './llm.js';
import { env } from '../config/env.js';

export class LocalProvider implements LLMProvider {
  private client: OpenAI;

  constructor() {
    this.client = new OpenAI({
      apiKey: env.localApiKey,
      baseURL: env.localBaseUrl,
    });
  }

  async complete(messages: Message[]): Promise<ModelResponse> {
    const response = await this.client.chat.completions.create({
      model: env.localModel,
      messages: messages.map((msg) => {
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

    return {
      type: 'text',
      text,
    };
  }
}