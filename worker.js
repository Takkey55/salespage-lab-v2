const ALLOWED_EVENTS = new Set([
  'visit',
  'audit_run',
  'detail_click',
  'surgery_visit',
  'checkout_click',
]);

const ALLOWED_PAGE_TYPES = new Set(['lp', 'note', 'cf', 'b2b', 'other']);

function getJstDateString(offsetDays = 0) {
  const now = new Date(Date.now() + 9 * 60 * 60 * 1000 - offsetDays * 86400 * 1000);
  return now.toISOString().slice(0, 10);
}

function sanitizeSrc(raw) {
  if (typeof raw !== 'string') return 'direct';
  const cleaned = raw.trim().toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 32);
  return cleaned || 'direct';
}

function sanitizePageType(raw) {
  if (typeof raw !== 'string') return '';
  const cleaned = raw.trim().toLowerCase();
  if (ALLOWED_PAGE_TYPES.has(cleaned)) return cleaned;
  if (cleaned.includes('note')) return 'note';
  if (cleaned.includes('cf') || cleaned.includes('crowd')) return 'cf';
  if (cleaned.includes('lp')) return 'lp';
  if (cleaned.includes('b2b')) return 'b2b';
  return 'other';
}

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data, null, 2), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

async function handleTrack(request, env) {
  if (request.method !== 'POST') {
    return jsonResponse({ ok: false, error: 'Method Not Allowed' }, 405);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ ok: false, error: 'Invalid JSON' }, 400);
  }

  const event = typeof body.event === 'string' ? body.event.trim() : '';
  if (!ALLOWED_EVENTS.has(event)) {
    return jsonResponse({ ok: false, error: 'Invalid event' }, 400);
  }

  const src = sanitizeSrc(body.src);
  const pageType = event === 'audit_run' ? sanitizePageType(body.pageType) : '';

  if (!env.METRICS_KV) {
    return jsonResponse({ ok: true, persisted: false, reason: 'METRICS_KV not bound' }, 200);
  }

  const dateKey = `metrics:${getJstDateString(0)}`;
  let dayData = await env.METRICS_KV.get(dateKey, 'json');
  if (!dayData || typeof dayData !== 'object') {
    dayData = { sources: {} };
  }
  if (!dayData.sources || typeof dayData.sources !== 'object') {
    dayData.sources = {};
  }
  if (!dayData.sources[src]) {
    dayData.sources[src] = {
      visit: 0,
      audit_run: 0,
      detail_click: 0,
      surgery_visit: 0,
      checkout_click: 0,
      pageTypes: {},
    };
  }

  const bucket = dayData.sources[src];
  bucket[event] = (bucket[event] || 0) + 1;
  if (event === 'audit_run' && pageType) {
    if (!bucket.pageTypes) bucket.pageTypes = {};
    bucket.pageTypes[pageType] = (bucket.pageTypes[pageType] || 0) + 1;
  }

  await env.METRICS_KV.put(dateKey, JSON.stringify(dayData), {
    expirationTtl: 60 * 60 * 24 * 180,
  });

  return jsonResponse({ ok: true, persisted: true, date: dateKey.slice(8), src, event }, 200);
}

function emptyTotals() {
  return {
    visit: 0,
    audit_run: 0,
    detail_click: 0,
    surgery_visit: 0,
    checkout_click: 0,
    pageTypes: {},
  };
}

function addInto(target, srcObj) {
  for (const k of ['visit', 'audit_run', 'detail_click', 'surgery_visit', 'checkout_click']) {
    target[k] += srcObj[k] || 0;
  }
  if (srcObj.pageTypes) {
    for (const [pt, count] of Object.entries(srcObj.pageTypes)) {
      target.pageTypes[pt] = (target.pageTypes[pt] || 0) + (count || 0);
    }
  }
}

function renderHtmlReport(report) {
  const rows = Object.entries(report.bySource)
    .sort((a, b) => (b[1].visit + b[1].audit_run) - (a[1].visit + a[1].audit_run))
    .map(([src, d]) => `
      <tr>
        <td><code>${src}</code></td>
        <td>${d.visit}</td>
        <td>${d.audit_run}</td>
        <td>${d.detail_click}</td>
        <td>${d.surgery_visit}</td>
        <td><strong>${d.checkout_click}</strong></td>
        <td>${Object.entries(d.pageTypes).map(([k, v]) => `${k}:${v}`).join(', ') || '-'}</td>
      </tr>
    `)
    .join('');

  const t = report.totals;
  const html = `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Funnel Metrics (${report.days}d)</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #0f172a; color: #e2e8f0; padding: 24px; max-width: 960px; margin: 0 auto; }
  h1 { font-size: 1.35rem; margin-bottom: 6px; }
  .meta { color: #94a3b8; font-size: 0.85rem; margin-bottom: 20px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; margin-bottom: 24px; }
  .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 14px; }
  .card .label { font-size: 0.75rem; color: #94a3b8; }
  .card .val { font-size: 1.6rem; font-weight: 700; color: #f8fafc; margin-top: 4px; }
  table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; font-size: 0.9rem; }
  th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #334155; }
  th { background: #0f172a; color: #94a3b8; font-weight: 600; font-size: 0.8rem; }
  code { background: #334155; padding: 2px 6px; border-radius: 4px; font-size: 0.85rem; }
  .warn { background: #451a03; border: 1px solid #b45309; color: #fde68a; padding: 12px 14px; border-radius: 8px; margin-bottom: 18px; font-size: 0.88rem; }
</style>
</head>
<body>
  <h1>Funnel Metrics Dashboard</h1>
  <div class="meta">直近 ${report.days} 日間（JST） / internal除外: ${report.includeInternal ? 'OFF（含める）' : 'ON（本番のみ）'} / KV状態: ${report.kvBound ? '接続済み' : '未バインド'}</div>
  ${!report.kvBound ? '<div class="warn">METRICS_KV がまだバインドされていません。Cloudflare Workers の Settings → Bindings で KV (FUNNEL_METRICS) を変数名 METRICS_KV で紐づけると記録が始まります。</div>' : ''}
  <div class="cards">
    <div class="card"><div class="label">ツール訪問 (visit)</div><div class="val">${t.visit}</div></div>
    <div class="card"><div class="label">診断実行 (audit_run)</div><div class="val">${t.audit_run}</div></div>
    <div class="card"><div class="label">詳細遷移 (detail_click)</div><div class="val">${t.detail_click}</div></div>
    <div class="card"><div class="label">詳細閲覧 (surgery_visit)</div><div class="val">${t.surgery_visit}</div></div>
    <div class="card"><div class="label">決済クリック (checkout)</div><div class="val">${t.checkout_click}</div></div>
  </div>
  <table>
    <thead>
      <tr><th>経路 (src)</th><th>訪問</th><th>診断</th><th>詳細クリック</th><th>詳細閲覧</th><th>決済クリック</th><th>診断対象の内訳</th></tr>
    </thead>
    <tbody>${rows || '<tr><td colspan="7" style="color:#94a3b8;">データがありません</td></tr>'}</tbody>
  </table>
</body>
</html>`;
  return new Response(html, {
    status: 200,
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

async function handleStats(request, env) {
  const url = new URL(request.url);
  const expectedKey = env.STATS_KEY || 'faa-metrics-2026';
  if (url.searchParams.get('key') !== expectedKey) {
    return jsonResponse({ ok: false, error: 'Unauthorized' }, 401);
  }

  const days = Math.min(60, Math.max(1, parseInt(url.searchParams.get('days') || '14', 10) || 14));
  const includeInternal = url.searchParams.get('include_internal') === '1';
  const format = url.searchParams.get('format') || 'json';

  const totals = emptyTotals();
  const internalTotals = emptyTotals();
  const bySource = {};
  const daily = [];

  const kvBound = Boolean(env.METRICS_KV);

  if (kvBound) {
    const dates = [];
    for (let i = 0; i < days; i++) {
      dates.push(getJstDateString(i));
    }
    const results = await Promise.all(
      dates.map((d) => env.METRICS_KV.get(`metrics:${d}`, 'json'))
    );

    dates.forEach((date, idx) => {
      const dayData = results[idx];
      if (!dayData || !dayData.sources) return;
      const dayFiltered = {};
      for (const [src, counts] of Object.entries(dayData.sources)) {
        if (src === 'internal') {
          addInto(internalTotals, counts);
          if (!includeInternal) continue;
        }
        dayFiltered[src] = counts;
        if (!bySource[src]) bySource[src] = emptyTotals();
        addInto(bySource[src], counts);
        addInto(totals, counts);
      }
      if (Object.keys(dayFiltered).length > 0) {
        daily.push({ date, sources: dayFiltered });
      }
    });
  }

  const report = {
    ok: true,
    kvBound,
    days,
    includeInternal,
    totals,
    bySource,
    internalTotals,
    daily,
  };

  if (format === 'html') {
    return renderHtmlReport(report);
  }
  return jsonResponse(report, 200);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === '/api/track') {
      return handleTrack(request, env);
    }
    if (url.pathname === '/api/stats') {
      return handleStats(request, env);
    }

    return env.ASSETS.fetch(request);
  },
};
