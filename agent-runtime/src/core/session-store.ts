import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import type { SessionState } from './session.js';

export class SessionStore {
  constructor(private baseDir = path.resolve('.my-agent', 'sessions')) {}

  async save(session: SessionState): Promise<void> {
    await mkdir(this.baseDir, { recursive: true });
    const filePath = path.join(this.baseDir, `${session.id}.json`);
    await writeFile(filePath, JSON.stringify(session, null, 2), 'utf8');
  }

  async load(sessionId: string): Promise<SessionState | null> {
    try {
      const filePath = path.join(this.baseDir, `${sessionId}.json`);
      const content = await readFile(filePath, 'utf8');
      return JSON.parse(content) as SessionState;
    } catch {
      return null;
    }
  }
}