import http from 'k6/http';
import crypto from 'k6/crypto';
import { check, sleep } from 'k6';

export const options = {
  vus: 20,
  duration: '20s',
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

const SECRET = __ENV.GITHUB_WEBHOOK_SECRET || 'sentinel_dev_secret';
const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

export default function () {
  const deliveryId = `k6-${__VU}-${__ITER}-${Date.now()}`;
  const payload = JSON.stringify({
    repository: { full_name: 'PranavRoy07/sentinel-demo' },
    pull_request: {
      number: 1000 + __ITER,
      title: `Load test PR #${__ITER}`,
      user: { login: 'k6-runner' },
      head: { ref: 'perf/load' },
      diff: '+++ b/core/calc.py\n+def add(a, b):\n+    return a + b\n',
    },
  });
  const sig = 'sha256=' + crypto.hmac('sha256', SECRET, payload, 'hex');
  const res = http.post(`${BASE_URL}/webhooks/github`, payload, {
    headers: {
      'Content-Type': 'application/json',
      'X-Hub-Signature-256': sig,
      'X-GitHub-Delivery': deliveryId,
    },
  });
  check(res, { 'status is 200': (r) => r.status === 200 });
  sleep(0.1);
}
