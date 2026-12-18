// POST /api/notify — invio push protetto da Bearer NOTIFY_SECRET.
import { handleNotify } from '../_push.js';

export async function onRequest(context) {
  return handleNotify(context);
}
