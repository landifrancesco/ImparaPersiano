// Persistenza opzionale su DynamoDB (sostituisce Vercel KV/Upstash).
// Se TABLE_NAME non e' impostata, configured() e' false e l'app continua
// a funzionare con i soli progressi in localStorage, come su Vercel senza KV.
// @aws-sdk/client-dynamodb e' incluso nel runtime Lambda nodejs20.x:
// nessuna dipendenza da installare. Il require e' pigro, cosi' i test
// locali possono girare senza SDK ne' tabella.
const TABLE = process.env.TABLE_NAME || '';

let client = null;
function ddb() {
  if (!client) {
    const { DynamoDBClient } = require('@aws-sdk/client-dynamodb');
    client = new DynamoDBClient({});
  }
  return client;
}

function configured() { return !!TABLE; }

// Valori salvati come stringa JSON nell'attributo "v", chiave "pk":
// stesse chiavi logiche del KV Vercel (farsi:progress, farsi:latestLesson,
// farsi:lesson:<data>, farsi:audioManifest).
async function get(key) {
  if (!TABLE) return null;
  const { GetItemCommand } = require('@aws-sdk/client-dynamodb');
  const r = await ddb().send(new GetItemCommand({
    TableName: TABLE,
    Key: { pk: { S: key } },
    ConsistentRead: true,
  }));
  if (!r.Item || !r.Item.v) return null;
  try { return JSON.parse(r.Item.v.S); } catch (e) { return r.Item.v.S; }
}

async function set(key, value) {
  if (!TABLE) throw new Error('TABLE_NAME non configurata');
  const { PutItemCommand } = require('@aws-sdk/client-dynamodb');
  await ddb().send(new PutItemCommand({
    TableName: TABLE,
    Item: { pk: { S: key }, v: { S: JSON.stringify(value) } },
  }));
  return true;
}

module.exports = { configured, get, set };
