import { handleAuth } from '../_auth.js';

// /api/auth/register|login|migrate-username|delete|logout|me (username, nessuna email) (vedi ../_auth.js)
export async function onRequest({ request, env }) {
  return handleAuth({ request, env });
}
