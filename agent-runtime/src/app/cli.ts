import { randomUUID } from 'node:crypto';
import { LocalProvider } from '../models/local-provider.js';
import { ToolRegistry } from '../tools/registry.js';
import { ReadFileTool } from '../tools/builtin/read-file-tool.js';
import { WriteFileTool } from '../tools/builtin/write-file-tool.js';
import { EditFileTool } from '../tools/builtin/edit-file-tool.js';
import { BashTool } from '../tools/builtin/bash-tool.js';
import { GlobTool } from '../tools/builtin/glob-tool.js';
import { GrepTool } from '../tools/builtin/grep-tool.js';
import { BasicPermissionPolicy } from '../permissions/policy.js';
import { QueryEngine } from '../core/query-engine.js';
import { Agent } from '../core/agent.js';
import { startRepl } from './repl.js';
import { SessionStore } from '../core/session-store.js';
import { ContextManager } from '../context/context-manager.js';

export async function runCli() {
  const session = {
    id: randomUUID(),
    cwd: process.cwd(),
    messages: [],
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  };

  const registry = new ToolRegistry();
  registry.register(new ReadFileTool());
  registry.register(new WriteFileTool());
  registry.register(new EditFileTool());
  registry.register(new BashTool());
  registry.register(new GlobTool());
  registry.register(new GrepTool());

  const model = new LocalProvider();
  const policy = new BasicPermissionPolicy();
  const sessionStore = new SessionStore();
  const contextManager = new ContextManager();

  await startRepl((approve) => {
    const engine = new QueryEngine(
      session,
      model,
      registry,
      policy,
      sessionStore,
      contextManager,
      approve,
    );

    return new Agent(engine);
  });
}