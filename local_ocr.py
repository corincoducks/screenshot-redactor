"""Optional loopback-only OCR endpoint. Python 3.10+ and Tesseract required."""
import csv
import io
import json
import re
import shutil
import struct
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PORT = 8765
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
ORIGINS = {"http://" + h for h in HOSTS}
LIMIT = 25 * 1024 * 1024
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)(?:\+82 *[.\-]? *|0)(?:1[016789]|2|[3-6][1-5]|70) *[.\-]? *\d{3,4} *[.\-]? *\d{4}(?!\d)")


def sensitive_rects(tsv, width, height):
    lines = {}
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        word = (row.get("text") or "").strip()
        if word and row.get("level") == "5":
            key = tuple(row[k] for k in ("page_num", "block_num", "par_num", "line_num"))
            lines.setdefault(key, []).append((word, *(int(row[a]) for a in ("left", "top", "width", "height"))))
    result = []
    for words in lines.values():
        text = ""
        spans = []
        for word, x, y, w, h in words:
            if text:
                text += " "
            s = len(text)
            text += word
            spans.append((s, len(text), x, y, w, h))
        for pattern in (EMAIL, PHONE):
            for m in pattern.finditer(text):
                boxes = [b for b in spans if b[0] < m.end() and b[1] > m.start()]
                x, y = max(0, min(b[2] for b in boxes)-4), max(0,min(b[3] for b in boxes)-4)
                right = min(width,max(b[2]+b[4] for b in boxes)+4)
                bottom = min(height,max(b[3]+b[5] for b in boxes)+4)
                result.append(dict(x=x,y=y,w=right-x,h=bottom-y))
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, code, data=b"", mime="text/plain"):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") not in HOSTS:
            return self.reply(403)
        if self.path not in ("/", "/index.html"):
            return self.reply(404)
        self.reply(200, Path(__file__).with_name("index.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/ocr":
            return self.reply(404)
        if self.headers.get("Host") not in HOSTS or self.headers.get("Origin") not in ORIGINS:
            return self.reply(403)
        if self.headers.get_content_type() != "image/png":
            return self.reply(415)
        try:
            n = int(self.headers.get("Content-Length","0"))
            if not 24 <= n <= LIMIT:
                return self.reply(413)
            self.connection.settimeout(8)
            data = self.rfile.read(n)
            if len(data) != n or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
                return self.reply(400)
            w, h = struct.unpack(">II",data[16:24])
            if not w or not h or w*h > 24_000_000:
                return self.reply(413)
            p = subprocess.run([self.server.ocr,"stdin","stdout","--psm","11","tsv"],input=data,capture_output=True,timeout=25,check=True)
            self.reply(200,json.dumps(sensitive_rects(p.stdout.decode("utf-8",errors="replace"),w,h)).encode(),"application/json")
        except (ValueError, OSError, subprocess.SubprocessError):
            self.reply(422)


if __name__ == "__main__":
    exe = shutil.which("tesseract")
    if not exe:
        raise SystemExit("Tesseract 실행 파일을 PATH에서 찾을 수 없습니다. README를 확인하세요.")
    with HTTPServer(("127.0.0.1",PORT),Handler) as server:
        server.ocr = exe
        print(f"Open http://127.0.0.1:{PORT} (Ctrl+C to stop)",flush=True)
        server.serve_forever()
