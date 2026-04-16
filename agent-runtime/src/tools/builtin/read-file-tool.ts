import { readFile } from 'node:fs/promises';
import path from 'node:path';
import type { Tool } from '../tool.js';

interface ReadFileInput {
  path: string;
}

export class ReadFileTool implements Tool<ReadFileInput> {
  name = 'read_file';
  description = 'Read a file from disk';
  inputSchema = {
    type: 'object',
    properties: {
      path: { type: 'string', description: 'Path to the file' },
    },
    required: ['path'],
    additionalProperties: false,
  };

  async execute(input: ReadFileInput, _ctx: any) {
    const fullPath = path.resolve(input.path);
    const content = await readFile(fullPath, 'utf8');

    return {
      success: true,
      output: content,
    };
  }
}