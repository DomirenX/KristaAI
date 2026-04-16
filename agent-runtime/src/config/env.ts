import 'dotenv/config';

function getEnv(name: string, fallback?: string): string {
  const value = process.env[name] ?? fallback;

  if (value === undefined || value === '') {
    throw new Error(`Missing required environment variable: ${name}`);
  }

  return value;
}

export const env = {
  localApiKey: getEnv('LOCAL_API_KEY', 'dummy'),
  localModel: getEnv('LOCAL_MODEL', 'local-model'),
  localBaseUrl: getEnv('LOCAL_BASE_URL', 'http://127.0.0.1:8000/v1'),
};