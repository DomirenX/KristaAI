import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import type { Tool } from '../tool.js';

interface EditFileInput {
  path: string;
  oldText: string;
  newText: string;
}

export class EditFileTool implements Tool<EditFileInput> {
  name = 'edit_file';
  description = 'Replace text inside a file';
  dangerous = true;
  inputSchema = {
    type: 'object',
    properties: {
      path: { type: 'string' },
      oldText: { type: 'string' },
      newText: { type: 'string' },
    },
    required: ['path', 'oldText', 'newText'],
    additionalProperties: false,
  };

  async execute(input: EditFileInput, _ctx: any) {
    const fullPath = path.resolve(input.path);
    const content = await readFile(fullPath, 'utf8');

    if (!content.includes(input.oldText)) {
      return {
        success: false,
        output: `Text not found in file: ${fullPath}`,
      };
    }

    const updated = content.replace(input.oldText, input.newText);
    await writeFile(fullPath, updated, 'utf8');

    return {
      success: true,
      output: `Edited file: ${fullPath}`,
    };
  }
}