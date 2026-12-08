"""
Builds standalone dashboard.html for AkhandBharat2.0 1-Year Startup & Innovation Calendar.
"""

import json
import os

DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(DIR, "posts_database.json")
HISTORY_FILE = os.path.join(DIR, "published_history.json")
DASHBOARD_FILE = os.path.join(DIR, "dashboard.html")

with open(DB_FILE, "r", encoding="utf-8") as f:
    posts = json.load(f)

history = []
if os.path.exists(HISTORY_FILE):
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
    except Exception:
        history = []

posts_json = json.dumps(posts, ensure_ascii=False)
history_json = json.dumps(history, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>AkhandBharat2.0 | 1-Year Startup & Innovation Hub (730 Posts)</title>
  <style>
    :root {{ --fb: #1877f2; --saffron: #f97316; --bg: #f0f2f5; --card: #fff; --text: #1c1e21; --sub: #65676b; --border: #dddfe2; --ok: #0f7b4c; }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ background: var(--bg); color: var(--text); padding: 24px; }}
    header {{ background: var(--card); padding: 22px; border-radius: 12px; border: 1px solid var(--border); margin-bottom: 22px; position: sticky; top: 12px; z-index: 100; }}
    h1 {{ color: var(--fb); font-size: 22px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .badge {{ background: #fff7ed; color: var(--saffron); border: 1px solid #fed7aa; padding: 3px 10px; border-radius: 14px; font-size: 12px; font-weight: 700; }}
    .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-top: 14px; }}
    .stat {{ background: #f8fafc; border: 1px solid var(--border); padding: 12px; border-radius: 8px; }}
    .stat .n {{ font-size: 20px; font-weight: 700; color: var(--fb); }}
    .stat .l {{ font-size: 12px; color: var(--sub); }}
    .controls {{ display: flex; gap: 8px; margin-top: 16px; flex-wrap: wrap; align-items: center; }}
    .fbtn {{ background: white; border: 1px solid var(--border); padding: 6px 12px; border-radius: 18px; font-size: 12px; cursor: pointer; }}
    .fbtn.active {{ background: var(--fb); color: white; border-color: var(--fb); font-weight: 600; }}
    .search {{ padding: 6px 12px; border-radius: 18px; border: 1px solid var(--border); font-size: 13px; width: 220px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(410px, 1fr)); gap: 18px; }}
    .card {{ background: var(--card); border-radius: 10px; border: 1px solid var(--border); padding: 18px; display: flex; flex-direction: column; justify-content: space-between; }}
    .card.live {{ border-left: 5px solid var(--ok); }}
    .card.q {{ border-left: 5px solid var(--fb); }}
    .pill {{ font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 10px; }}
    .m {{ background: #fff3e0; color: #e65100; }}
    .e {{ background: #e8eaf6; color: #283593; }}
    .body {{ font-size: 13px; line-height: 1.48; white-space: pre-wrap; background: #fafafa; border: 1px solid #eee; border-radius: 8px; padding: 12px; max-height: 230px; overflow-y: auto; margin: 10px 0; }}
    .btn {{ background: var(--fb); color: white; border: none; padding: 6px 12px; border-radius: 14px; font-size: 12px; cursor: pointer; font-weight: 600; }}
  </style>
</head>
<body>
  <header>
    <h1>
      <span>AkhandBharat2.0 | 1-Year Startup &amp; Innovation Automation (730 Posts)</span>
      <span class="badge">09:00 AM &amp; 05:30 PM Daily</span>
    </h1>
    <div class="stats">
      <div class="stat"><div class="n">{len(posts)}</div><div class="l">1-Year Total (365 Days)</div></div>
      <div class="stat"><div class="n" style="color:var(--ok);">{len(history)}</div><div class="l">Published Live</div></div>
      <div class="stat"><div class="n">{len(posts)-len(history)}</div><div class="l">Queued</div></div>
      <div class="stat"><div class="n">2 / day</div><div class="l">Startup &amp; Innovation</div></div>
    </div>
    <div class="controls">
      <button class="fbtn active" onclick="setF('All', this)">All ({len(posts)})</button>
      <button class="fbtn" onclick="setF('LIVE', this)">Live ({len(history)})</button>
      <button class="fbtn" onclick="setF('QUEUED', this)">Queued</button>
      <button class="fbtn" onclick="setF('morning', this)">09:00 AM Blueprints</button>
      <button class="fbtn" onclick="setF('evening', this)">05:30 PM Stories</button>
      <input id="q" class="search" placeholder="Search startup, AI, India..." oninput="render()" />
      <span id="cnt" style="margin-left:auto;font-size:12px;color:var(--sub);"></span>
    </div>
  </header>
  <div class="grid" id="grid"></div>
  <script>
    const all = {posts_json};
    const hist = new Set({history_json}.map(h => h.id));
    let f = 'All', lim = 60;
    function setF(v, b) {{ f = v; lim = 60; document.querySelectorAll('.fbtn').forEach(x=>x.classList.remove('active')); b.classList.add('active'); render(); }}
    function render() {{
      const q = document.getElementById('q').value.toLowerCase();
      let list = all;
      if (f==='LIVE') list = list.filter(p=>hist.has(p.id));
      else if (f==='QUEUED') list = list.filter(p=>!hist.has(p.id));
      else if (f==='morning' || f==='evening') list = list.filter(p=>p.slot_key===f);
      if (q) list = list.filter(p => p.topic.toLowerCase().includes(q) || p.full_text.toLowerCase().includes(q) || p.pillar.toLowerCase().includes(q));
      const vis = list.slice(0, lim);
      document.getElementById('cnt').textContent = `Showing ${{vis.length}} of ${{list.length}}`;
      document.getElementById('grid').innerHTML = vis.map(p => `
        <div class="card ${{hist.has(p.id)?'live':'q'}}">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span class="pill ${{p.slot_key==='morning'?'m':'e'}}">${{p.date}} • ${{p.time}}</span>
              <strong style="font-size:12px;color:var(--fb);">Day ${{p.day_number}} • ${{p.pillar}}</strong>
            </div>
            <h3 style="font-size:15px;margin:8px 0;">${{p.topic}}</h3>
            <div class="body">${{p.full_text.replace(/</g,'&lt;')}}</div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:11px;font-weight:700;">${{hist.has(p.id)?'✅ LIVE':'⏳ QUEUED'}} (${{p.media_type}})</span>
            <button class="btn" onclick='navigator.clipboard.writeText(${{JSON.stringify(p.full_text)}})'>Copy Post</button>
          </div>
        </div>`).join('') + (list.length > lim ? `<div style="grid-column:1/-1;text-align:center;"><button class="btn" onclick="lim+=60;render()">Load More</button></div>` : '');
    }}
    render();
  </script>
</body>
</html>"""

with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
    f.write(html)
print("Dashboard updated at:", DASHBOARD_FILE)
