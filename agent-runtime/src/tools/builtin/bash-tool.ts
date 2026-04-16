import { execa } from 'execa';
import type { Tool } from '../tool.js';

interface BashInput {
  command: string;
}

export class BashTool implements Tool<BashInput> {
  name = 'bash';
  description = 'Run a shell command';
  dangerous = true;
  inputSchema = {
    type: 'object',
    properties: {
      command: { type: 'string', description: 'Shell command to execute' },
    },
    required: ['command'],
    additionalProperties: false,
  };

  async execute(input: BashInput, _ctx: any) {
    const result = await execa(input.command, {
      shell: true,
      timeout: 10000,
    });

    return {
      success: true,
      output: [result.stdout, result.stderr].filter(Boolean).join('\n'),
    };
  }
}