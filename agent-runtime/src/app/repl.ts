import readline from 'node:readline/promises';
import { stdin as input, stdout as output } from 'node:process';
import type { Agent } from '../core/agent.js';
import { renderEvent } from '../ui/renderer.js';

export async function startRepl(
  createAgent: (approve: (prompt: string) => Promise<boolean>) => Agent,
) {
  const rl = readline.createInterface({ input, output });

  const approve = async (prompt: string): Promise<boolean> => {
    const answer = await rl.question(`${prompt} [y/N]: `);
    return ['y', 'yes'].includes(answer.trim().toLowerCase());
  };

  const agent = createAgent(approve);

  while (true) {
    const answer = await rl.question('> ');

    if (answer.trim() === 'exit') {
      rl.close();
      break;
    }

    for await (const event of agent.run(answer)) {
      await renderEvent(event);
    }
  }
}