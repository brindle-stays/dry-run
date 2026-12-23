"""Two copies of the tool server behind one address: python toolserver/start.py

It runs until Ctrl+C. Every start begins with a fresh copy of the data.
"""
import json
import shutil
import signal
import sqlite3
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import uvicorn  # noqa: E402

from toolserver import front, issuer  # noqa: E402

PORTS = (8501, 8502)


def fresh_data():
    """New keys, a new copy of the data, and an empty list of calls."""
    issuer.make_keys()
    data = issuer.MADE / "night.db"
    shutil.copy(HERE.parent / "data" / "brindle.db", data)
    with sqlite3.connect(data) as file:
        file.execute("CREATE TABLE lists (label TEXT PRIMARY KEY, search TEXT)")
    file.close()
    (issuer.MADE / "calls.jsonl").write_text("", encoding="utf-8")


def main():
    fresh_data()
    copies = {port: subprocess.Popen(
        [sys.executable, str(HERE / "server.py"), str(port), *sys.argv[1:]])
        for port in PORTS}
    pids = {port: copy.pid for port, copy in copies.items()}
    (issuer.MADE / "copies.json").write_text(json.dumps(pids), encoding="utf-8")
    print("tool server: http://localhost:8500/mcp, copies on 8501 and 8502", flush=True)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit())  # so the copies stop with us
    try:
        uvicorn.run(front.app, port=8500, log_level="error")
    finally:
        for copy in copies.values():
            copy.terminate()


if __name__ == "__main__":
    main()
