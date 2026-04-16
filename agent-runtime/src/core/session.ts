export type Role = 'system' | 'user' | 'assistant' | 'tool';

export interface Message
{
    role: Role;
    content: string;
    name?: string;
}

export interface SessionState
{
    id: string;
    cwd: string;
    messages: Message[];
    createdAt: string;
    updatedAt: string;
}