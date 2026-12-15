const ALLOWED_EVENTS = new Set([
  'visit',
  'scroll_50',
  'form_focus',
  'audit_run',
  'detail_click',
  'surgery_visit',
  'checkout_click',
]);

const ALLOWED_PAGE_TYPES = new Set(['lp', 'note', 'cf', 'b2b', 'other']);
const EVENT_LABELS = {
  visit: 'ツール訪問',
  scroll_50: '50%スクロール',
  form_focus: '入力欄フォーカス',
  audit_run: '診断実行',
  detail_click: '詳細ボタンクリック',
  surgery_visit: '詳細ページ閲覧',
  checkout_click: '決済ボタンクリック',
};

function getJstNow() {
  return new Date(Date.now() + 9 * 60 * 60 * 1000);
}

function getJstDateString(offsetDays = 0) {
  const d = new Date(Date.now() + 9 * 60 * 60 * 1000 - offsetDays * 86400 * 1000);
  return d.toISOString().slice(0, 10);
}

function getJstTimestampString() {
  const iso = getJstNow().toISOString(); // YYYY-MM-DDTHH:MM:SS.sssZ (shifted +9h)
  return `${iso.slice(5, 10).replace('-', '/')} ${iso.slice(11, 19)}`;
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

function sanitizeMeta(raw, maxLen = 40) {
  if (typeof raw !== 'string') return '';
  return raw.trim().replace(/[<>"'`]/g, '').slice(0, maxLen);
}

function detectDevice(request) {
  const ua = (request.headers.get('User-Agent') || '').toLowerCase();
  if (/iphone|android|mobile|ipad/.test(ua)) return 'Mobile';
  return 'Desktop';
}

function extractReferrerHost(rawRef) {
  if (!rawRef || typeof rawRef !== 'string') return 'direct';
  try {
    const u = new URL(rawRef);
    return u.hostname.slice(0, 48);
  } catch {
    return 'direct';
  }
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
  const field = event === 'form_focus' ? sanitizeMeta(body.field, 24) : '';
  const refHost = extractReferrerHost(body.referrer);
  const device = detectDevice(request);
  const ts = getJstTimestampString();
  const dateStr = getJstDateString(0);

  if (!env.METRICS_KV) {
    return jsonResponse({ ok: true, persisted: false, reason: 'METRICS_KV not bound' }, 200);
  }

  const dateKey = `metrics:${dateStr}`;
  let dayData = await env.METRICS_KV.get(dateKey, 'json');
  if (!dayData || typeof dayData !== 'object') {
    dayData = { sources: {}, logs: [] };
  }
  if (!dayData.sources || typeof dayData.sources !== 'object') {
    dayData.sources = {};
  }
  if (!Array.isArray(dayData.logs)) {
    dayData.logs = [];
  }

  if (!dayData.sources[src]) {
    dayData.sources[src] = {
      visit: 0,
      scroll_50: 0,
      form_focus: 0,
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

  // Append individual timestamped event log (newest first, cap 200/day)
  dayData.logs.unshift({
    ts,
    date: dateStr,
    src,
    event,
    device,
    ref: refHost,
    detail: pageType || field || '-',
  });
  if (dayData.logs.length > 200) {
    dayData.logs = dayData.logs.slice(0, 200);
  }

  await env.METRICS_KV.put(dateKey, JSON.stringify(dayData), {
    expirationTtl: 60 * 60 * 24 * 180,
  });

  return jsonResponse({ ok: true, persisted: true, ts, src, event }, 200);
}

function emptyTotals() {
  return {
    visit: 0,
    scroll_50: 0,
    form_focus: 0,
    audit_run: 0,
    detail_click: 0,
    surgery_visit: 0,
    checkout_click: 0,
    pageTypes: {},
  };
}

function addInto(target, srcObj) {
  for (const k of ['visit', 'scroll_50', 'form_focus', 'audit_run', 'detail_click', 'surgery_visit', 'checkout_click']) {
    target[k] += srcObj[k] || 0;
  }
  if (srcObj.pageTypes) {
    for (const [pt, count] of Object.entries(srcObj.pageTypes)) {
      target.pageTypes[pt] = (target.pageTypes[pt] || 0) + (count || 0);
    }
  }
}

function pct(num, den) {
  if (!den) return '0%';
  return `${Math.round((num / den) * 100)}%`;
}

function escapeHtml(s) {
  return String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderHtmlReport(report) {
  const t = report.totals;

  const sourceRows = Object.entries(report.bySource)
    .sort((a, b) => (b[1].visit + b[1].audit_run) - (a[1].visit + a[1].audit_run))
    .map(([src, d]) => `
      <tr>
        <td><code>${escapeHtml(src)}</code></td>
        <td>${d.visit}</td>
        <td>${d.scroll_50} <span class="sub">(${pct(d.scroll_50, d.visit)})</span></td>
        <td>${d.form_focus} <span class="sub">(${pct(d.form_focus, d.visit)})</span></td>
        <td><strong>${d.audit_run}</strong> <span class="sub">(${pct(d.audit_run, d.visit)})</span></td>
        <td>${d.detail_click}</td>
        <td><strong>${d.checkout_click}</strong></td>
      </tr>
    `)
    .join('');

  const dailyRows = report.daily
    .map((day) => {
      const entries = Object.entries(day.sources)
        .map(([src, d]) => `<code>${escapeHtml(src)}</code>: 訪問${d.visit} / 50%読${d.scroll_50 || 0} / 入力${d.form_focus || 0} / 診断${d.audit_run} / 決済${d.checkout_click}`)
        .join('<br>');
      return `<tr><td><strong>${escapeHtml(day.date)}</strong></td><td>${entries}</td></tr>`;
    })
    .join('');

  const logRows = report.recentLogs
    .slice(0, 100)
    .map((l) => `
      <tr>
        <td class="mono">${escapeHtml(l.ts)}</td>
        <td><code>${escapeHtml(l.src)}</code></td>
        <td><span class="badge ev-${escapeHtml(l.event)}">${escapeHtml(EVENT_LABELS[l.event] || l.event)}</span></td>
        <td>${escapeHtml(l.device || '-')}</td>
        <td class="sub">${escapeHtml(l.ref || '-')}</td>
        <td class="sub">${escapeHtml(l.detail || '-')}</td>
      </tr>
    `)
    .join('');

  const html = `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Funnel Metrics Dashboard (${report.days}d)</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #0b1120; color: #e2e8f0; padding: 24px; max-width: 1120px; margin: 0 auto; }
  h1 { font-size: 1.4rem; margin: 0 0 6px; }
  h2 { font-size: 1.05rem; margin: 28px 0 10px; color: #93c5fd; border-left: 3px solid #38bdf8; padding-left: 10px; }
  .meta { color: #94a3b8; font-size: 0.84rem; margin-bottom: 18px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin-bottom: 22px; }
  .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 14px; }
  .card .label { font-size: 0.74rem; color: #94a3b8; }
  .card .val { font-size: 1.55rem; font-weight: 700; color: #f8fafc; margin-top: 4px; }
  .card .rate { font-size: 0.78rem; color: #38bdf8; margin-top: 2px; }
  table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; font-size: 0.86rem; margin-bottom: 14px; }
  th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #334155; vertical-align: top; }
  th { background: #0f172a; color: #94a3b8; font-weight: 600; font-size: 0.78rem; }
  code { background: #334155; color: #f8fafc; padding: 2px 6px; border-radius: 4px; font-size: 0.82rem; }
  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.82rem; white-space: nowrap; }
  .sub { color: #94a3b8; font-size: 0.78rem; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background: #334155; color: #e2e8f0; }
  .ev-visit { background: #1e3a8a; color: #bfdbfe; }
  .ev-scroll_50 { background: #164e63; color: #a5f3fc; }
  .ev-form_focus { background: #4c1d95; color: #ddd6fe; }
  .ev-audit_run { background: #065f46; color: #a7f3d0; }
  .ev-detail_click, .ev-surgery_visit { background: #78350f; color: #fde68a; }
  .ev-checkout_click { background: #991b1b; color: #fecaca; }
  .warn { background: #451a03; border: 1px solid #b45309; color: #fde68a; padding: 12px 14px; border-radius: 8px; margin-bottom: 18px; font-size: 0.86rem; }
</style>
</head>
<body>
  <h1>Funnel Metrics Dashboard</h1>
  <div class="meta">直近 ${report.days} 日間（JST） / internal除外: ${report.includeInternal ? 'OFF（含める）' : 'ON（本番のみ）'} / KV状態: ${report.kvBound ? '接続済み' : '未バインド'}</div>
  ${!report.kvBound ? '<div class="warn">METRICS_KV が未バインドです。</div>' : ''}

  <div class="cards">
    <div class="card"><div class="label">1. ツール訪問</div><div class="val">${t.visit}</div><div class="rate">入口母数</div></div>
    <div class="card"><div class="label">2. 50%読了</div><div class="val">${t.scroll_50}</div><div class="rate">訪問比 ${pct(t.scroll_50, t.visit)}</div></div>
    <div class="card"><div class="label">3. 入力欄タッチ</div><div class="val">${t.form_focus}</div><div class="rate">訪問比 ${pct(t.form_focus, t.visit)}</div></div>
    <div class="card"><div class="label">4. 診断実行</div><div class="val">${t.audit_run}</div><div class="rate">訪問比 ${pct(t.audit_run, t.visit)}</div></div>
    <div class="card"><div class="label">5. 詳細遷移</div><div class="val">${t.detail_click}</div><div class="rate">診断比 ${pct(t.detail_click, t.audit_run)}</div></div>
    <div class="card"><div class="label">6. 決済クリック</div><div class="val">${t.checkout_click}</div><div class="rate">詳細比 ${pct(t.checkout_click, t.detail_click)}</div></div>
  </div>

  <h2>経路別ファネル転換率（どこ経由で、どこで落ちているか）</h2>
  <table>
    <thead>
      <tr><th>経路 (src)</th><th>訪問</th><th>50%読了</th><th>入力タッチ</th><th>診断実行</th><th>詳細クリック</th><th>決済クリック</th></tr>
    </thead>
    <tbody>${sourceRows || '<tr><td colspan="7" class="sub">データがありません</td></tr>'}</tbody>
  </table>

  <h2>リアルタイム訪問・挙動ログ（何月何日・何時何分・どの経路・端末・参照元）</h2>
  <table>
    <thead>
      <tr><th>日時 (JST)</th><th>経路 (src)</th><th>イベント</th><th>端末</th><th>参照元 (Referrer)</th><th>詳細</th></tr>
    </thead>
    <tbody>${logRows || '<tr><td colspan="6" class="sub">※日時ログは今回の改修以降のアクセスから1件ずつ記録されます</td></tr>'}</tbody>
  </table>

  <h2>日別サマリー</h2>
  <table>
    <thead>
      <tr><th>日付 (JST)</th><th>経路別内訳</th></tr>
    </thead>
    <tbody>${dailyRows || '<tr><td colspan="2" class="sub">データがありません</td></tr>'}</tbody>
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
  const recentLogs = [];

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
      if (Array.isArray(dayData.logs)) {
        for (const l of dayData.logs) {
          if (!includeInternal && l.src === 'internal') continue;
          recentLogs.push(l);
        }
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
    recentLogs: recentLogs.slice(0, 100),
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
