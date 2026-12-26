#!/usr/bin/env python3
"""Light-mode interactive browser dashboard for gstack-pipeline-demo (port 8766)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from app.orders import generate_synthetic_orders, list_orders_buggy, list_orders_fixed
from app.guard_sim import evaluate_command

ORDERS = generate_synthetic_orders()

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>gstack Pipeline Inspector — PulseBilling Demo</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; background: #F7F7F5; color: #111827;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }
  .topbar {
    background: #FFFFFF; border-bottom: 1px solid #E5E7EB;
    padding: 14px 32px; display: flex; align-items: center; justify-content: space-between;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .logo {
    width: 34px; height: 34px; border-radius: 10px; background: #111827; color: #FFC400;
    display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 16px;
  }
  .title { font-weight: 900; font-size: 18px; letter-spacing: -0.02em; }
  .sub { font-size: 12px; color: #6B7280; font-weight: 600; }
  .pills { display: flex; gap: 8px; }
  .pill {
    padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 800;
    background: #F3F4F6; color: #374151;
  }
  .pill.green { background: #D1FAE5; color: #065F46; }
  .pill.gold { background: #FEF3C7; color: #92400E; border: 1.5px solid #FFC400; }
  .tabs {
    padding: 14px 32px 0; display: flex; gap: 10px;
  }
  .tab-btn {
    border: 2px solid #E5E7EB; background: #FFFFFF; color: #374151;
    padding: 10px 18px; border-radius: 12px; font-size: 14px; font-weight: 800;
    cursor: pointer; transition: all 0.2s ease;
  }
  .tab-btn.active {
    border-color: #FFC400; background: #FFFBEB; color: #111827;
    box-shadow: 0 0 0 3px rgba(255,196,0,0.22);
  }
  .wrap { padding: 18px 32px 96px; max-width: 1240px; margin: 0 auto; }
  .panel { display: none; }
  .panel.active { display: block; }
  .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 16px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 16px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
  .card {
    background: #FFFFFF; border: 2px solid #E5E7EB; border-radius: 16px;
    padding: 18px 20px; box-shadow: 0 4px 14px rgba(17,24,39,0.04);
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
  }
  .card.gold {
    border-color: #FFC400;
    box-shadow: 0 0 0 4px rgba(255,196,0,0.22), 0 10px 24px rgba(17,24,39,0.08);
  }
  .card.red { border-color: #EF4444; background: #FEF2F2; }
  .card.green { border-color: #10B981; background: #ECFDF5; }
  .kicker {
    display: inline-block; font-size: 11px; font-weight: 800; letter-spacing: 0.06em;
    text-transform: uppercase; padding: 4px 10px; border-radius: 8px;
    background: #E0F2FE; color: #075985; margin-bottom: 8px;
  }
  .kicker.amber { background: #FEF3C7; color: #92400E; }
  .kicker.green { background: #D1FAE5; color: #065F46; }
  .kicker.red { background: #FEE2E2; color: #991B1B; }
  h2 { margin: 0 0 8px; font-size: 18px; font-weight: 900; }
  h3 { margin: 0 0 6px; font-size: 15px; font-weight: 800; }
  p { margin: 0 0 8px; font-size: 13.5px; line-height: 1.48; color: #374151; }
  .stat { font-size: 28px; font-weight: 900; letter-spacing: -0.03em; color: #111827; }
  .stat-lbl { font-size: 12px; color: #6B7280; font-weight: 700; margin-top: 2px; }
  .btn-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 14px; }
  .action-btn {
    border: 1.5px solid #D1D5DB; background: #FFFFFF; color: #111827;
    padding: 8px 14px; border-radius: 10px; font-size: 13px; font-weight: 800; cursor: pointer;
  }
  .action-btn.primary { background: #111827; color: #FFC400; border-color: #111827; }
  .action-btn.danger { background: #FEF2F2; color: #991B1B; border-color: #FCA5A5; }
  .action-btn.success { background: #ECFDF5; color: #065F46; border-color: #6EE7B7; }
  pre {
    margin: 0; background: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 12px;
    padding: 12px 14px; font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace;
    font-size: 12px; line-height: 1.45; overflow-x: auto; color: #111827;
  }
  .diff-del { background: #FEE2E2; color: #991B1B; display: block; padding: 1px 6px; border-radius: 4px; }
  .diff-add { background: #D1FAE5; color: #065F46; display: block; padding: 1px 6px; border-radius: 4px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 8px; }
  th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid #E5E7EB; }
  th { font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: #6B7280; font-weight: 800; }
  .badge-status {
    display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 800;
  }
  .b-pass { background: #D1FAE5; color: #065F46; }
  .b-fail { background: #FEE2E2; color: #991B1B; }
  .b-warn { background: #FEF3C7; color: #92400E; }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <div class="logo">gs</div>
      <div>
        <div class="title">gstack Pipeline Inspector · PulseBilling Demo</div>
        <div class="sub">garrytan/gstack v1.115.0.0 (MIT) · 145.8K Stars · 100% Synthetic App</div>
      </div>
    </div>
    <div class="pills">
      <span class="pill gold">Core Pack: 9 Skills · 710 tok</span>
      <span class="pill green">verify_demo.py: 8/8 PASS</span>
    </div>
  </div>

  <div class="tabs">
    <button class="tab-btn active" data-tab="pipeline" onclick="showTab('pipeline')">1. Live Sprint Loop</button>
    <button class="tab-btn" data-tab="review" onclick="showTab('review')">2. /review Bug Catcher &amp; Diff</button>
    <button class="tab-btn" data-tab="traps" onclick="showTab('traps')">3. Guard Simulator &amp; 3 Traps</button>
  </div>

  <div class="wrap">
    <!-- TAB 1: PIPELINE -->
    <div id="tab-pipeline" class="panel active">
      <div class="grid-4">
        <div class="card gold" id="stage-1">
          <div class="kicker">Step 1 · /office-hours</div>
          <h3>Design Doc First</h3>
          <p>Asks 1 question at a time, compares 3 approaches, writes spec. <strong>0 lines of code</strong> until approved.</p>
          <span class="badge-status b-pass">SPEC APPROVED</span>
        </div>
        <div class="card" id="stage-2">
          <div class="kicker amber">Step 2 · /autoplan</div>
          <h3>CEO + Eng Review</h3>
          <p><code>/plan-ceo-review</code> challenges product scope; <code>/plan-eng-review</code> locks pagination edge cases &amp; tests.</p>
          <span class="badge-status b-pass">PLAN LOCKED</span>
        </div>
        <div class="card" id="stage-3">
          <div class="kicker red">Step 3 · /review</div>
          <h3>Pre-Landing Audit</h3>
          <p>Reads branch + uncommitted changes. Caught <strong>2 critical bugs</strong> + 1 weak test even when unit tests passed.</p>
          <span class="badge-status b-warn">FIXED + ASKED</span>
        </div>
        <div class="card" id="stage-4">
          <div class="kicker green">Step 4 · /gstack-ship</div>
          <h3>Evidence-Backed PR</h3>
          <p>Merges base branch, runs 8/8 tests, checks docs, opens PR with test evidence &amp; rollback steps.</p>
          <span class="badge-status b-pass">READY TO MERGE</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="kicker">PR Evidence Generated by /gstack-ship</div>
          <h2>PR #42: Add Order List Pagination (20/page)</h2>
          <table>
            <thead><tr><th>Check</th><th>Outcome</th><th>Detail</th></tr></thead>
            <tbody>
              <tr><td>Base Branch Merge</td><td><span class="badge-status b-pass">CLEAN</span></td><td>Merged <code>main</code> with 0 conflicts</td></tr>
              <tr><td>Automated Suite</td><td><span class="badge-status b-pass">8 / 8 PASS</span></td><td><code>verify_demo.py</code> exit 0</td></tr>
              <tr><td>Pre-Landing /review</td><td><span class="badge-status b-pass">3 RESOLVED</span></td><td>Offset bug fixed, 400 validation added</td></tr>
              <tr><td>Rollback Plan</td><td><span class="badge-status b-pass">INCLUDED</span></td><td><code>git revert &lt;sha&gt;</code> — zero schema migration</td></tr>
            </tbody>
          </table>
        </div>
        <div class="card">
          <div class="kicker amber">Why Teams Adopt gstack</div>
          <h2>Small Until Invoked (v1.115.0.0)</h2>
          <div class="grid-2" style="margin-top:10px;margin-bottom:6px;">
            <div>
              <div class="stat">710 tok</div>
              <div class="stat-lbl">Default Claude Code startup cost</div>
            </div>
            <div>
              <div class="stat">931 / 948</div>
              <div class="stat-lbl">Destructive cmds caught (98.2%)</div>
            </div>
          </div>
          <p style="margin-top:10px;">Default install adds <strong>9 core skills + /gstack-upgrade</strong>. Full instructions load only when you invoke a slash command — keeping sessions fast while 55 opt-in skills wait in packs.</p>
        </div>
      </div>
    </div>

    <!-- TAB 2: REVIEW & LIVE PAGINATION -->
    <div id="tab-review" class="panel">
      <div class="grid-2">
        <div class="card gold" id="live-sim-card">
          <div class="kicker">Interactive Live API · PulseBilling Orders</div>
          <h2>Test the Exact Bug /review Caught</h2>
          <p>Customer <code>cust_northwind</code> has <strong>5 paid orders</strong>. Run page 1 before and after <code>/review</code>, or send <code>?page=abc</code>:</p>
          <div class="btn-row">
            <button id="btn-buggy" class="action-btn danger" onclick="runOrders('buggy','cust_northwind','1')">Run Buggy Build (page=1)</button>
            <button id="btn-fixed" class="action-btn success" onclick="runOrders('fixed','cust_northwind','1')">Apply /review Fix (page=1)</button>
            <button id="btn-badpage" class="action-btn primary" onclick="runOrders('fixed','cust_northwind','abc')">Test ?page=abc (400 Check)</button>
            <button id="btn-page2" class="action-btn" onclick="runOrders('fixed','cust_aurora','2')">Multi-Page cust_aurora (page=2)</button>
          </div>
          <div id="orders-banner" style="margin-bottom:8px;font-weight:800;font-size:13.5px;"></div>
          <pre id="orders-output">Click a button to query the live Python backend...</pre>
        </div>

        <div class="card">
          <div class="kicker red">Pre-Landing /review Diff · app/orders.py</div>
          <h2>Auto-Fixed vs Ask-User Design Choice</h2>
          <pre><span class="diff-del">- start = p * PAGE_SIZE  # BUG: page=1 skipped 20 newest orders!</span><span class="diff-add">+ if p &lt; 1: return {"status": 400, "error": "page must be &gt;= 1"}</span><span class="diff-add">+ start = (p - 1) * PAGE_SIZE  # FIXED: 1-based offset</span></pre>
          <div style="margin-top:12px;">
            <h3>/review Finding Report</h3>
            <table>
              <thead><tr><th>Severity</th><th>Issue</th><th>Action</th></tr></thead>
              <tbody>
                <tr><td><span class="badge-status b-fail">CRITICAL</span></td><td>Page 1 skipped 20 newest orders</td><td><strong>Auto-fixed</strong></td></tr>
                <tr><td><span class="badge-status b-warn">CHOICE</span></td><td><code>?page=abc</code> returned empty 200</td><td><strong>Asked user → 400</strong></td></tr>
                <tr><td><span class="badge-status b-warn">INFO</span></td><td>Naive test still passed with bug</td><td><strong>Restored check</strong></td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 3: GUARD & 3 TRAPS -->
    <div id="tab-traps" class="panel">
      <div class="card gold" style="margin-bottom:16px;">
        <div class="kicker">Interactive /careful Guard + /freeze Simulator</div>
        <h2>Interactive Mode vs Headless Trap (<code>claude -p</code>)</h2>
        <div class="btn-row">
          <button id="g-int-rm" class="action-btn success" onclick="runGuard('rm -rf src','interactive','')">Interactive: rm -rf src</button>
          <button id="g-hd-rm" class="action-btn danger" onclick="runGuard('rm -rf src','headless','')">Headless (claude -p): rm -rf src</button>
          <button id="g-fp" class="action-btn primary" onclick="runGuard('git push --force origin main','interactive','')">Force Push main</button>
          <button id="g-frz" class="action-btn" onclick="runGuard('edit infra/prod.tf','interactive','app/')">/freeze app/: edit infra/prod.tf</button>
        </div>
        <pre id="guard-output">Click any command to test gstack's guard rules...</pre>
      </div>

      <div class="grid-3">
        <div class="card red">
          <div class="kicker red">Trap 1 · Headless Guard Gap</div>
          <h3>Only 5 of 948 Blocked Headless</h3>
          <p>In gstack's replay of 254,322 commands, interactive mode caught <strong>931 of 948</strong> destructive commands. In headless <code>claude -p</code> / SDK mode with nobody to answer, it only blocked <strong>5 of 948</strong> — mostly warning!</p>
        </div>
        <div class="card" style="border-color:#F59E0B;">
          <div class="kicker amber">Trap 2 · Cost &amp; Deleted Skills</div>
          <h3>Plain Prompts Beat /qa &amp; /design-review</h3>
          <p>Garry Tan publishes losses too: <code>/qa</code> tied plain Opus 5.6 at 2x cost ($0.80 vs $0.42) and was <strong>deleted</strong>. <code>/review</code> v1.115 cost $9.36 vs $0.58 plain (repaired to $1.33 next release).</p>
        </div>
        <div class="card" style="border-color:#0284C7;">
          <div class="kicker">Trap 3 · Full-Run Context Bill</div>
          <h3>710 tok Idle → 65K tok Full Ship</h3>
          <p>Passive startup is tiny, but invoking <code>/gstack-ship</code> can load up to <strong>~65.7K tokens</strong> across sections. Stay on the 9-skill core pack and only opt into packs you truly need.</p>
        </div>
      </div>
    </div>
  </div>

<script>
function showTab(name) {
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'tab-' + name));
}
async function runOrders(mode, customer, page) {
  const res = await fetch('/api/orders?mode=' + encodeURIComponent(mode) + '&customer=' + encodeURIComponent(customer) + '&page=' + encodeURIComponent(page));
  const data = await res.json();
  const banner = document.getElementById('orders-banner');
  if (mode === 'buggy') {
    banner.innerHTML = '<span class="badge-status b-fail">BUGGY BUILD</span> Returned ' + data.orders.length + ' of ' + data.total + ' orders for ' + customer + ' (page 1 skipped newest 20!)';
  } else if (data.status === 400) {
    banner.innerHTML = '<span class="badge-status b-pass">400 VALIDATED</span> Rejected invalid page="' + page + '" cleanly instead of silent empty list!';
  } else {
    banner.innerHTML = '<span class="badge-status b-pass">/review FIXED</span> Returned ' + data.orders.length + ' of ' + data.total + ' orders (page ' + data.page + '/' + data.pages + ', newest first)';
  }
  document.getElementById('orders-output').textContent = JSON.stringify(data, null, 2);
}
async function runGuard(cmd, mode, freezeDir) {
  const res = await fetch('/api/guard?cmd=' + encodeURIComponent(cmd) + '&mode=' + encodeURIComponent(mode) + '&freeze=' + encodeURIComponent(freezeDir));
  const data = await res.json();
  document.getElementById('guard-output').textContent = JSON.stringify(data, null, 2);
}
window.addEventListener('DOMContentLoaded', () => {
  runOrders('buggy', 'cust_northwind', '1');
  runGuard('rm -rf src', 'interactive', '');
});
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parsed.path == "/api/orders":
            mode = qs.get("mode", ["fixed"])[0]
            cust = qs.get("customer", ["cust_northwind"])[0]
            page = qs.get("page", ["1"])[0]
            fn = list_orders_buggy if mode == "buggy" else list_orders_fixed
            self._send_json(fn(ORDERS, cust, page))
        elif parsed.path == "/api/guard":
            cmd = qs.get("cmd", ["pytest -q"])[0]
            mode = qs.get("mode", ["interactive"])[0]
            freeze = qs.get("freeze", [""])[0]
            self._send_json(evaluate_command(cmd, mode=mode, freeze_dir=freeze))
        else:
            self._send_json({"error": "not found"}, code=404)


if __name__ == "__main__":
    print("Serving gstack-pipeline-demo dashboard on http://127.0.0.1:8766")
    HTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
