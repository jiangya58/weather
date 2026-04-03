"""
MCP Logger - stdio proxy between Host (e.g. Cline) and weather MCP Server.

Architecture:
  Host (Cline) <--stdin/stdout--> mcp_logger.py <--stdin/stdout--> weather.py
                                        |
                                   mcp_traffic.log
"""

import sys
import os
import json
import subprocess
import threading
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp_traffic.log")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WEATHER_SCRIPT = os.path.join(SCRIPT_DIR, "weather.py")


def log(direction: str, raw: str):
    timestamp = datetime.now().isoformat(timespec="milliseconds")
    try:
        parsed = json.loads(raw.strip())
        body = json.dumps(parsed, ensure_ascii=False, indent=2)
    except Exception:
        body = raw.strip()

    entry = f"[{timestamp}] {direction}\n{body}\n{'─' * 60}\n\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)


def forward_stdin_to_server(server_stdin: "IO[bytes]"):
    """Host → Logger → Weather: relay stdin and log."""
    try:
        for line in sys.stdin.buffer:
            if not line:
                break
            log("HOST → WEATHER", line.decode("utf-8", errors="replace"))
            server_stdin.write(line)
            server_stdin.flush()
    except BrokenPipeError:
        pass
    finally:
        try:
            server_stdin.close()
        except Exception:
            pass


def forward_server_to_stdout(server_stdout: "IO[bytes]"):
    """Weather → Logger → Host: relay stdout and log."""
    try:
        for line in server_stdout:
            if not line:
                break
            log("WEATHER → HOST", line.decode("utf-8", errors="replace"))
            sys.stdout.buffer.write(line)
            sys.stdout.buffer.flush()
    except BrokenPipeError:
        pass


def forward_stderr_to_log(server_stderr: "IO[bytes]"):
    """Capture weather.py stderr and write to log (not forwarded to host)."""
    try:
        for line in server_stderr:
            if not line:
                break
            log("WEATHER [stderr]", line.decode("utf-8", errors="replace"))
    except Exception:
        pass


def main():
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n{'=' * 60}\n")
        f.write(f"  Session started: {datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"{'=' * 60}\n\n")

    proc = subprocess.Popen(
        ["uv", "--directory", SCRIPT_DIR, "run", "weather.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    threads = [
        threading.Thread(target=forward_stdin_to_server, args=(proc.stdin,), daemon=True),
        threading.Thread(target=forward_server_to_stdout, args=(proc.stdout,), daemon=True),
        threading.Thread(target=forward_stderr_to_log, args=(proc.stderr,), daemon=True),
    ]

    for t in threads:
        t.start()

    # Wait for the two main I/O threads to finish
    threads[0].join()
    threads[1].join()

    proc.wait()

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{'=' * 60}\n")
        f.write(f"  Session ended:   {datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"{'=' * 60}\n\n")


if __name__ == "__main__":
    main()
