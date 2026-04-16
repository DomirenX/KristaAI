import { QueryEngine } from './query-engine.js';

export class Agent {
  constructor(private engine: QueryEngine) {}

  run(input: string) {
    return this.engine.submitTurn(input);
  }
}