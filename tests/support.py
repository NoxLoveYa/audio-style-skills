"""Shared by the tests: the scripts on the path, small real sounds, and a local server."""
import io
import math
import os
import struct
import sys
import tempfile
import threading
import unittest
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "audio-sources" / "scripts"
sys.path.insert(0, str(SCRIPTS))


def wav_bytes(seconds=0.1, frequency=440):
    out = io.BytesIO()
    with wave.open(out, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(8000)
        file.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * frequency * i / 8000)))
                                  for i in range(int(8000 * seconds))))
    return out.getvalue()


class TempCase(unittest.TestCase):
    """Each test has its own folder and cache, and never sees a proxy or an ffmpeg of the machine."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()
        patches = [mock.patch.dict(os.environ, {"AUDIO_STYLES_CACHE": str(self.folder / "cache"), "NO_PROXY": "*"}),
                   mock.patch("shutil.which", return_value=None)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def serve(self, routes):
        """Start a server on a free port. routes: path -> (status, headers, body). Returns (base, requests)."""
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append((self.path, dict(self.headers)))
                status, headers, body = routes.get(self.path, (404, {}, b""))
                self.send_response(status)
                for name, value in {"Content-Length": str(len(body)), **headers}.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}", requests
