"""Serve the project folder so viewers can be opened at http://localhost:<PORT>/models.html"""
import functools, http.server, os
from pathlib import Path

root = Path(__file__).resolve().parent.parent
port = int(os.environ.get("PORT", 8765))
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
print(f"serving {root} at http://localhost:{port}/models.html", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
