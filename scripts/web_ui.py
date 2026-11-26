from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from core.ledger import NexusLedger


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="3" />
  <title>SANN Nexus Chain :: EARTH-SOL-ANT-SAG-0002</title>
  <style>
    body { background: #0a0e14; color: #c5d1eb; font-family: monospace; margin: 24px; }
    .header { border-bottom: 1px solid #1f2937; padding-bottom: 12px; margin-bottom: 20px; }
    .badge { background: #064e3b; color: #34d399; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    .block { background: #111827; border: 1px solid #1f2937; border-left: 4px solid #38bdf8; padding: 14px; margin-bottom: 12px; border-radius: 6px; }
    .hash { color: #38bdf8; word-break: break-all; }
    .meta { color: #9ca3af; font-size: 0.9em; margin-bottom: 6px; }
    pre { background: #0d1117; padding: 10px; border-radius: 4px; overflow-x: auto; color: #a7f3d0; }
  </style>
</head>
<body>
  <div class="header">
    <h2>SANN NEXUS CHAIN // LOCAL NODE EXPLORER</h2>
    <div>Registry: <strong>EARTH-SOL-ANT-SAG-0002</strong> | Origin: Antipolo Nexus | Status: <span class="badge">CHAIN VALID ({count} BLOCKS)</span></div>
  </div>
  {blocks_html}
</body>
</html>
"""


def load_chain_data():
    if os.path.exists("ledger_state.json"):
        with open("ledger_state.json", "r", encoding="utf-8") as f:
            return json.load(f)
    ledger = NexusLedger()
    return [b.to_dict() for b in ledger.chain]


class NexusExplorerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        chain = load_chain_data()
        blocks_html = ""
        for b in reversed(chain):
            payload_str = json.dumps(b["payload"], indent=2)
            blocks_html += f"""
            <div class="block">
              <div class="meta">BLOCK #{b['index']} | SECTOR: {b['sector']} | TS: {b['timestamp']:.2f}</div>
              <div><strong>HASH:</strong> <span class="hash">{b['hash']}</span></div>
              <div><strong>PREV:</strong> <span class="hash">{b['previous_hash']}</span></div>
              <pre>{payload_str}</pre>
            </div>
            """
        page = HTML_TEMPLATE.format(count=len(chain), blocks_html=blocks_html).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    port = 8080
    print(f"[EXPLORER] SANN Nexus Web UI running at http://localhost:{port} (Press Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), NexusExplorerHandler).serve_forever()
