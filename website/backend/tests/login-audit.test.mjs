import assert from 'node:assert/strict';
import { once } from 'node:events';
import test from 'node:test';
import express from 'express';
import { rateLimit } from 'express-rate-limit';
import { auditLogin } from '../dist/middleware/login-audit.js';

test('login audit correlates failures and warns on the rate limit without logging input', async (t) => {
  const info = t.mock.method(console, 'info', () => {});
  const warn = t.mock.method(console, 'warn', () => {});
  const app = express();
  app.use(express.json());
  const limiter = rateLimit({ windowMs: 60_000, limit: 1 });
  app.post('/test-failure', auditLogin, limiter, (_req, res) => res.sendStatus(401));
  app.post('/test-success', auditLogin, (_req, res) => res.sendStatus(200));
  app.post('/test-csrf', auditLogin, (_req, res) => res.sendStatus(403));

  const server = app.listen(0, '127.0.0.1');
  t.after(() => new Promise((resolve, reject) => {
    server.close((error) => error ? reject(error) : resolve());
  }));
  await once(server, 'listening');
  const baseUrl = `http://127.0.0.1:${server.address().port}`;
  const privateInput = ['demo@example.test', 'password-marker', 'session-marker', 'csrf-marker'];

  async function post(path, status) {
    const response = await fetch(`${baseUrl}${path}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Cookie: `sid=${privateInput[2]}`,
        'X-CSRF-Token': privateInput[3],
        'X-Request-Id': 'client-id',
      },
      body: JSON.stringify({ email: privateInput[0], password: privateInput[1] }),
    });
    await response.text();
    assert.equal(response.status, status);
    const id = response.headers.get('x-request-id');
    assert.match(id, /^[0-9a-f-]{36}$/);
    return id;
  }

  await post('/test-success', 200);
  await post('/test-csrf', 403);
  assert.equal(info.mock.callCount() + warn.mock.callCount(), 0);

  const failureId = await post('/test-failure', 401);
  const warningId = await post('/test-failure', 429);
  await post('/test-failure', 429);
  assert.notEqual(failureId, warningId);

  const expected = [
    { log: info, level: 'info', event: 'auth.login_failed', requestId: failureId, status: 401 },
    { log: warn, level: 'warn', event: 'auth.login_rate_limited', requestId: warningId, status: 429 },
  ];
  for (const { log, ...fields } of expected) {
    assert.equal(log.mock.callCount(), 1);
    const [line] = log.mock.calls[0].arguments;
    for (const marker of [...privateInput, 'client-id']) assert.ok(!line.includes(marker));
    const { timestamp, ...record } = JSON.parse(line);
    assert.equal(new Date(timestamp).toISOString(), timestamp);
    assert.deepEqual(record, { ...fields, sourceIp: '127.0.0.1' });
  }
});
