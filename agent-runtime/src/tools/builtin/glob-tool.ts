import fg from 'fast-glob';
import path from 'node:path';
import type { Tool } from '../tool.js';

interface GlobInput {
  pattern: string;
}

export class GlobTool implements Tool<GlobInput> {
  name = 'glob';
  description = 'Find files by glob pattern';
  inputSchema = {
    type: 'object',
    properties: {
      pattern: { type: 'string', description: 'Glob pattern' },
    },
    required: ['pattern'],
    additionalProperties: false,
  };

  async execute(input: GlobInput, ctx: any) {
    const cwd = ctx.session.cwd || process.cwd();

    const matches = await fg(input.pattern, {
      cwd,
      onlyFiles: true,
      dot: true,
    });

    const resolved = matches.map((file) => path.resolve(cwd, file));

    return {
      success: true,
      output: resolved.join('\n') || '(no matches)',
    };
  }
}