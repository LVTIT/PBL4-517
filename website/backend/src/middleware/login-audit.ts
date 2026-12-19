import { randomUUID } from 'node:crypto';
import type { RequestHandler } from 'express';
import type { AugmentedRequest } from 'express-rate-limit';

export const auditLogin: RequestHandler = (req, res, next) => {
  const requestId = randomUUID();
  res.setHeader('X-Request-Id', requestId);

  res.once('finish', () => {
    const status = res.statusCode;
    if (status !== 401 && status !== 429) return;

    const rateLimit = (req as AugmentedRequest).rateLimit;
    // Reuse the limiter's count and report the threshold crossing once,
    // instead of warning for every subsequent blocked request.
    if (status === 429 && (!rateLimit || rateLimit.used !== rateLimit.limit + 1)) return;

    const record = {
      timestamp: new Date().toISOString(),
      level: status === 401 ? 'info' : 'warn',
      event: status === 401 ? 'auth.login_failed' : 'auth.login_rate_limited',
      requestId,
      status,
      sourceIp: req.ip,
    };
    if (record.level === 'warn') console.warn(JSON.stringify(record));
    else console.info(JSON.stringify(record));
  });

  next();
};
