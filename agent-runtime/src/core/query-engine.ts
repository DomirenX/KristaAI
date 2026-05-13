import type { EngineEvent } from './events.js';
import type { SessionState, Message } from './session.js';
import type { LLMProvider } from '../models/llm.js';
import type { ToolRegistry } from '../tools/registry.js';
import type { PermissionPolicy } from '../permissions/policy.js';
import type { SessionStore } from './session-store.js';
import type { ContextManager } from '../context/context-manager.js';
import type { ApprovalHandler } from '../permissions/approval.js';

export class QueryEngine {
  constructor(
    private session: SessionState,
    private model: LLMProvider,
    private toolRegistry: ToolRegistry,
    private permissionPolicy: PermissionPolicy,
    private sessionStore: SessionStore,
    private contextManager: ContextManager,
    private approvalHandler: ApprovalHandler,
  ) {}

  async *submitTurn(userText: string): AsyncGenerator<EngineEvent> {
    const userMessage: Message = { role: 'user', content: userText };
    this.session.messages.push(userMessage);
    this.session.updatedAt = new Date().toISOString();
    await this.sessionStore.save(this.session);

    yield { type: 'status', message: 'Building context...' };

    const contextText = await this.contextManager.buildPromptContext(this.session.cwd);

    const modelMessages: Message[] = [
      {
        role: 'system',
        content: contextText,
      },
      ...this.session.messages,
    ];

    yield { type: 'status', message: 'Thinking...' };

    const tools = this.toolRegistry.toModelTools();
    const modelResponse = await this.model.complete(modelMessages, tools);

    if (modelResponse.type === 'text') {
      this.session.messages.push({
        role: 'assistant',
        content: modelResponse.text,
      });

      this.session.updatedAt = new Date().toISOString();
      await this.sessionStore.save(this.session);

      yield { type: 'final', message: modelResponse.text };
      return;
    }

    const tool = this.toolRegistry.get(modelResponse.toolName);

    if (!tool) {
      yield { type: 'error', error: `Tool not found: ${modelResponse.toolName}` };
      return;
    }

    const decision = await this.permissionPolicy.check(tool.name, modelResponse.input);

    if (decision === 'deny') {
      yield { type: 'error', error: `Tool denied: ${tool.name}` };
      return;
    }

    if (decision === 'ask') {
      const approved = await this.approvalHandler(`Allow tool "${tool.name}"?`);

      if (!approved) {
        yield { type: 'error', error: `Tool cancelled by user: ${tool.name}` };
        return;
      }
    }

    yield { type: 'tool_start', tool: tool.name, input: modelResponse.input };

    const result = await tool.execute(modelResponse.input, {
      session: this.session,
      permissionPolicy: this.permissionPolicy,
    });

    this.session.messages.push({
      role: 'tool',
      name: tool.name,
      content: result.output,
    });

    this.session.updatedAt = new Date().toISOString();
    await this.sessionStore.save(this.session);

    yield { type: 'tool_result', tool: tool.name, result: result.output };

    const followupMessages: Message[] = [
      { role: 'system', content: contextText },
      ...this.session.messages,
    ];

    const followupResponse = await this.model.complete(followupMessages, tools);

    const finalText = followupResponse.type === 'text'
      ? followupResponse.text
      : `[Tool called: ${followupResponse.toolName}]`;

    this.session.messages.push({
      role: 'assistant',
      content: finalText,
    });

    this.session.updatedAt = new Date().toISOString();
    await this.sessionStore.save(this.session);

    yield { type: 'final', message: finalText };
  }

  getState(): SessionState {
    return this.session;
  }
}