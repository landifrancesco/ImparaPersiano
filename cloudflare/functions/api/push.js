// /api/push/* — subscription notifiche (solo account loggati).
import { handlePush } from '../_push.js';

export async function onRequest(context) {
  return handlePush(context);
}
