"""Serve the story locally without a build or third-party packages."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXTRA = ROOT / "private/local/more.js"


class PreviewServer(ThreadingHTTPServer):
    # The page preloads many images and modules in parallel. Older Python
    # versions queue only five connections, which can drop requests on macOS.
    request_queue_size = 128


class PreviewHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 15
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".avif": "image/avif",
        ".webp": "image/webp",
        ".woff2": "font/woff2",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        if self.path == "/favicon.ico":
            # Browsers request this automatically.
            self.send_response(204)
            self.end_headers()
            return None
        target = Path(self.translate_path(self.path)).resolve()
        if not target.is_relative_to(ROOT) or any(
            part.startswith(".") for part in target.relative_to(ROOT).parts
        ):
            self.send_error(404)
            return None
        if target in (ROOT, ROOT / "index.html") and EXTRA.exists():
            # A local copy may add scenes of its own.
            page = (ROOT / "index.html").read_text().replace(
                "<html ", f'<html data-extra="{EXTRA.relative_to(ROOT)}" ', 1
            )
            body = page.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return BytesIO(body)
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)
        return None


if __name__ == "__main__":
    with PreviewServer(("127.0.0.1", 8774), PreviewHandler) as server:
        print("Open http://127.0.0.1:8774/ — Ctrl+C to stop", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
