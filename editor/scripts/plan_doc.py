#!/usr/bin/env python3
"""plan_doc.py transcript.json plan.html - script lines beside empty planning boxes, with a Copy plan button."""
import html, json, sys
TYPES = ["", "a-roll + text", "object", "device", "orbit", "listicle", "funnel", "script", "graph", "profile", "prompt",
         "pipeline", "selector", "audience", "brain", "rings", "roadmap", "calendar", "metaphor", "cta"]
d = json.load(open(sys.argv[1]))
rows = []
for i, s in enumerate(d["segments"], 1):
    opts = "".join(f"<option>{t}</option>" for t in TYPES)
    rows.append(f'<tr data-t="{s["start"]:.2f}-{s["end"]:.2f}"><td>{i}<br><small>{s["start"]:.1f}-{s["end"]:.1f}s</small></td>'
                f'<td class="s">{html.escape(s["text"].strip())}</td><td><select>{opts}</select>'
                '<textarea placeholder="Title text, what to show, reference screenshot name"></textarea></td></tr>')
page = """<!doctype html><meta charset="utf-8"><title>Edit plan</title><style>
body{font:15px/1.45 -apple-system,sans-serif;margin:32px;background:#151719;color:#eee}table{border-collapse:collapse;width:100%}
td{border:1px solid #333;padding:12px;vertical-align:top}.s{width:38%}textarea{width:100%;min-height:70px;margin-top:8px;
background:#202327;color:#eee;border:1px solid #444;border-radius:10px;padding:8px}select,button{padding:8px 12px;border-radius:10px}
button{background:#e8342f;color:#fff;border:0;font-weight:700;margin:16px 0}</style>
<h2>Edit plan: write what should be on screen for each line</h2><button onclick="copyPlan()">Copy plan</button>
<table>""" + "".join(rows) + """</table><button onclick="copyPlan()">Copy plan</button><script>
function copyPlan(){const out=[...document.querySelectorAll('tr')].map((r,i)=>`${i+1} [${r.dataset.t}] "${r.querySelector('.s').innerText}"
  scene: ${r.querySelector('select').value||'(editor decides)'}
  notes: ${r.querySelector('textarea').value||'-'}`).join('\\n');
navigator.clipboard.writeText(out).then(()=>alert('Plan copied. Paste it into the chat.'),()=>prompt('Copy this',out))}
</script>"""
open(sys.argv[2], "w").write(page)
print("wrote", sys.argv[2], len(rows), "lines")
