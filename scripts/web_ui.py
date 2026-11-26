from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from core.ledger import NexusLedger, NexusBlock
from harvester.resource_monitor import IdleResourceHarvester


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>SANN Nexus Chain :: EARTH-SOL-ANT-SAG-0002</title>
  <style>
    body { background: #0a0e14; color: #c5d1eb; font-family: monospace; margin: 24px; }
    .header { border-bottom: 1px solid #1f2937; padding-bottom: 14px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
    .badge { background: #064e3b; color: #34d399; padding: 4px 10px; border-radius: 4px; font-weight: bold; }
    .btn { background: #0284c7; color: #fff; border: none; padding: 10px 16px; border-radius: 6px; font-family: monospace; font-weight: bold; cursor: pointer; }
    .btn:hover { background: #0369a1; }
    .block { background: #111827; border: 1px solid #1f2937; border-left: 4px solid #38bdf8; padding: 14px; margin-bottom: 12px; border-radius: 6px; }
    .hash { color: #38bdf8; word-break: break-all; }
    .meta { color: #9ca3af; font-size: 0.9em; margin-bottom: 6px; }
    pre { background: #0d1117; padding: 10px; border-radius: 4px; overflow-x: auto; color: #a7f3d0; }
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h2 style="margin:0 0 6px 0;">SANN NEXUS CHAIN // LOCAL NODE EXPLORER</h2>
      <div>Registry: <strong>EARTH-SOL-ANT-SAG-0002</strong> | Origin: Antipolo Nexus | <span class="badge">CHAIN VALID (__COUNT__ BLOCKS)</span></div>
    </div>
    <form method="POST" action="/harvest" style="margin:0;">
      <button type="submit" class="btn">+ HARVEST &amp; APPEND BLOCK</button>
    </form>
  </div>
  __BLOCKS__
</body>
</html>
"""


def load_ledger() -> NexusLedger:
    ledger = NexusLedger()
    if os.path.exists("ledger_state.json"):
        with open("ledger_state.json", "r", encoding="utf-8") as f:
            raw = json.load(f)
        if raw:
            ledger.chain = []
            for item in raw:
                blk = NexusBlock(
                    index=item["index"],
                    timestamp=item["timestamp"],
                    sector=item["sector"],
                    payload=item["payload"],
                    previous_hash=item["previous_hash"],
                )
                blk.hash = item["hash"]
                ledger.chain.append(blk)
    return ledger


def save_ledger(ledger: NexusLedger) -> None:
    with open("ledger_state.json", "w", encoding="utf-8") as f:
        json.dump([b.to_dict() for b in ledger.chain], f, indent=2)


class NexusExplorerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        ledger = load_ledger()
        blocks_html = ""
        for b in reversed(ledger.chain):
            payload_str = json.dumps(b.payload, indent=2)
            blocks_html += f"""
            <div class="block">
              <div class="meta">BLOCK #{b.index} | SECTOR: {b.sector} | TS: {b.timestamp:.2f}</div>
              <div><strong>HASH:</strong> <span class="hash">{b.hash}</span></div>
              <div><strong>PREV:</strong> <span class="hash">{b.previous_hash}</span></div>
              <pre>{payload_str}</pre>
            </div>
            """
        page = (
            HTML_TEMPLATE.replace("__COUNT__", str(len(ledger.chain)))
            .replace("__BLOCKS__", blocks_html)
            .encode("utf-8")
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path == "/harvest":
            ledger = load_ledger()
            telemetry = IdleResourceHarvester().sample_telemetry()
            ledger.append_state(
                sector="EARTH-SOL-ANT-SAG",
                payload={"trigger": "WEB_EXPLORER_MANUAL", "telemetry": telemetry},
            )
            save_ledger(ledger)
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    port = 8899
    print(f"[EXPLORER] SANN Nexus Web UI live at http://127.0.0.1:{port}")
    HTTPServer(("", port), NexusExplorerHandler).serve_forever()
