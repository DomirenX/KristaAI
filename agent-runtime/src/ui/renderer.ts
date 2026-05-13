import yoctocolors from 'yoctocolors';
import type { EngineEvent } from '../core/events.js';

export async function renderEvent(event: EngineEvent) {
  switch (event.type) {
    case 'status':
      console.log(yoctocolors.cyan(`[status] ${event.message}`));
      break;
    case 'tool_start':
      console.log(yoctocolors.yellow(`[tool:start] ${event.tool}`), event.input);
      break;
    case 'tool_result':
      console.log(yoctocolors.green(`[tool:result] ${event.tool}`));
      console.log(String(event.result));
      break;
    case 'final':
      console.log(yoctocolors.white(event.message));
      break;
    case 'error':
      console.error(yoctocolors.red(`[error] ${event.error}`));
      break;
    case 'token':
      process.stdout.write(event.text);
      break;
  }
}