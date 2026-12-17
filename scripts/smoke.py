"""Start a temporary loopback server and check readiness."""

import socket
import subprocess
import sys
import time
from urllib.request import urlopen

with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
server = subprocess.Popen(
    [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.headless=true",
        "--server.address=127.0.0.1",
        f"--server.port={port}",
    ]
)
try:
    for _ in range(60):
        if server.poll() is not None:
            raise RuntimeError("Startup failed")
        try:
            with urlopen(
                f"http://127.0.0.1:{port}/_stcore/health", timeout=1
            ) as response:
                if response.read() == b"ok":
                    print("Streamlit healthy")
                    break
        except OSError:
            time.sleep(0.5)
    else:
        raise TimeoutError("Health check failed")
finally:
    server.terminate()
    server.wait(timeout=10)
