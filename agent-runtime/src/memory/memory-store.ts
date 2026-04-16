export interface MemoryItem {
  id: string;
  text: string;
  createdAt: string;
}

export class MemoryStore {
  private items: MemoryItem[] = [];

  add(text: string) {
    this.items.push({
      id: crypto.randomUUID(),
      text,
      createdAt: new Date().toISOString(),
    });
  }

  list(): MemoryItem[] {
    return this.items;
  }
}