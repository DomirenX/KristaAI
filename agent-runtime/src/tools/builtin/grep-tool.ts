import { readFile } from 'node:fs/promises';
import fg from 'fast-glob';
import path from 'node:path';
import type { Tool } from '../tool.js';

interface GrepInput {
  query: string;
  pattern?: string;
}

export class GrepTool implements Tool<GrepInput> {
  name = 'grep';
  description = 'Search for text in files';
  inputSchema = {
    type: 'object',
    properties: {
      query: { type: 'string', description: 'Text to search for' },
      pattern: { type: 'string', description: 'Optional glob pattern' },
    },
    required: ['query'],
    additionalProperties: false,
  };

  async execute(input: GrepInput, ctx: any) {
    const cwd = ctx.session.cwd || process.cwd();
    const globPattern = input.pattern || '**/*';

    const files = await fg(globPattern, {
      cwd,
      onlyFiles: true,
      dot: true,
      ignore: ['node_modules/**', '.git/**'],
    });

    const results: string[] = [];

    for (const file of files) {
      const fullPath = path.resolve(cwd, file);

      try {
        const content = await readFile(fullPath, 'utf8');
        const lines = content.split('\n');

        lines.forEach((line, index) => {
          if (line.includes(input.query)) {
            results.push(`${file}:${index + 1}: ${line}`);
          }
        });
      } catch {
        // ignore unreadable files
      }
    }

    return {
      success: true,
      output: results.join('\n') || '(no matches)',
    };
  }
}