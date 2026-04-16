import chalk from 'chalk';
import type { EngineEvent } from '../core/events.js';

export async function renderEvent(event: EngineEvent) {
  switch (event.type) {
    case 'status':
      console.log(chalk.cyan(`[status] ${event.message}`));
      break;
    case 'tool_start':
      console.log(chalk.yellow(`[tool:start] ${event.tool}`), event.input);
      break;
    case 'tool_result':
      console.log(chalk.green(`[tool:result] ${event.tool}`));
      console.log(String(event.result));
      break;
    case 'final':
      console.log(chalk.white(event.message));
      break;
    case 'error':
      console.error(chalk.red(`[error] ${event.error}`));
      break;
    case 'token':
      process.stdout.write(event.text);
      break;
  }
}