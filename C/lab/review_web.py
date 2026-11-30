"""Mở phiếu rà lần hai tại http://127.0.0.1:8016 bằng Python chuẩn."""
import csv
import json
import os
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import NamedTemporaryFile

from agreement import HEADER
from prepare_review import OUT

PAGE = Path(__file__).with_name("review.html")


class Review:
    def __init__(self, folder):
        self.folder = folder
        self.csv = folder / "review2.csv"
        self.labels = (folder / "scene_labels.txt").read_text(encoding="utf-8").splitlines()
        self.images = {p.stem: p for p in (folder / "images").iterdir()
                       if p.suffix.lower() in {".jpg", ".jpeg", ".png"}}
        self.read()

    def read(self):
        with self.csv.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != HEADER:
                raise ValueError("Sai tiêu đề CSV")
            rows = list(reader)
        ids = [r["id"] for r in rows]
        if len(set(ids)) != len(ids) or not ids or set(ids) != self.images.keys():
            raise ValueError("ID trong phiếu và thư mục ảnh không khớp")
        return rows

    def save(self, key, old, new):
        rows = self.read()
        row = next((r for r in rows if r["id"] == key), None)
        if row is None or not isinstance(new, dict) or set(new) != set(HEADER) or new["id"] != key:
            raise ValueError("Sai ID hoặc trường dữ liệu")
        if new["scene_visual"] not in ["", *self.labels] or not isinstance(new["comment"], str):
            raise ValueError("Nhãn cảnh hoặc ghi chú không hợp lệ")
        if (new["hard_visual"], new["junk"]) not in {
                ("", ""), ("0", ""), ("1", ""), ("", "0"), ("", "1"),
                ("0", "0"), ("1", "0"), ("0", "1")}:
            raise ValueError("Cặp nhãn độ khó và nhiễu không hợp lệ")
        if row == new:
            return True
        if row != old:
            return False
        row.update(new)
        with NamedTemporaryFile("w", encoding="utf-8", newline="", dir=self.folder, delete=False) as tmp:
            try:
                writer = csv.DictWriter(tmp, fieldnames=HEADER)
                writer.writeheader()
                writer.writerows(rows)
                tmp.flush()
                os.fsync(tmp.fileno())
            except BaseException:
                Path(tmp.name).unlink(missing_ok=True)
                raise
        try:
            os.replace(tmp.name, self.csv)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
        return True


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, content_type, status=200, download=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        if download:
            self.send_header("Content-Disposition", 'attachment; filename="review2.csv"')
        self.end_headers()
        self.wfile.write(data)

    def local_host(self):
        return self.headers.get("Host") in {f"{h}:{self.server.server_port}" for h in ("127.0.0.1", "localhost")}

    def do_GET(self):
        if not self.local_host():
            return self.send_error(403)
        review = self.server.review
        if self.path == "/":
            return self.reply(PAGE.read_bytes(), "text/html; charset=utf-8")
        if self.path == "/review":
            data = {"rows": review.read(), "labels": review.labels}
            return self.reply(json.dumps(data, ensure_ascii=False).encode(), "application/json")
        if self.path == "/review2.csv":
            return self.reply(review.csv.read_bytes(), "text/csv; charset=utf-8", download=True)
        match = re.fullmatch(r"/image/(i[0-9]+)", self.path)
        if match and match[1] in review.images:
            path = review.images[match[1]]
            return self.reply(path.read_bytes(), "image/png" if path.suffix.lower() == ".png" else "image/jpeg")
        self.send_error(404)

    def do_POST(self):
        if not self.local_host() or self.headers.get("Origin") != f"http://{self.headers['Host']}":
            return self.send_error(403)
        if self.path != "/review" or self.headers.get_content_type() != "application/json":
            return self.send_error(400)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 131072:
                return self.send_error(413)
            data = json.loads(self.rfile.read(size))
            if not self.server.review.save(data["id"], data["old"], data["new"]):
                return self.reply(b"conflict", "text/plain", HTTPStatus.CONFLICT)
        except (KeyError, TypeError, ValueError):
            return self.send_error(400)
        self.reply(b"{}", "application/json")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8016)
    args = parser.parse_args()
    try:
        review = Review(OUT)
        with HTTPServer(("127.0.0.1", args.port), Handler) as server:
            server.review = review
            print(f"Mở http://127.0.0.1:{server.server_port}/ • Phiếu: {review.csv}", flush=True)
            server.serve_forever()
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
