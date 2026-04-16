import { writeFile } from 'node:fs/promises';
import path from 'node:path';
import type { Tool } from '../tool.js';

interface WriteFileInput {
  path: string;
  content: string;
}

export class WriteFileTool implements Tool<WriteFileInput> {
  name = 'write_file';
  description = 'Write content to a file';
  dangerous = true;
  inputSchema = {
    type: 'object',
    properties: {
      path: { type: 'string', description: 'Path to the file' },
      content: { type: 'string', description: 'Content to write' },
    },
    required: ['path', 'content'],
    additionalProperties: false,
  };

  async execute(input: WriteFileInput, _ctx: any) {
    const fullPath = path.resolve(input.path);
    await writeFile(fullPath, input.content, 'utf8');

    return {
      success: true,
      output: `Wrote file: ${fullPath}`,
    };
  }
}