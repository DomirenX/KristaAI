import { runCli } from './app/cli.js';

runCli().catch((err) => {
  console.error(err);
  process.exit(1);
});