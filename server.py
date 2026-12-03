#!/usr/bin/env python3
"""Local persistence server for the personal web repository.

Run:
    python server.py --port 8765

The server exposes static files plus a tiny JSON API:
    GET    /api/health
    GET    /api/works
    POST   /api/works
    DELETE /api/works/<slug>
    GET    /api/download/<slug>.zip
"""

from __future__ import annotations

import argparse
import base64
import binascii
import io
import json
import os
import re
import shutil
import uuid
import zipfile
from datetime import datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlparse

BASE_DIR = Path(__file__).resolve().parent
WORKS_DIR = BASE_DIR / "works"
INDEX_FILE = BASE_DIR / "repository.json"
MAX_BODY_BYTES = 28 * 1024 * 1024
MAX_TOTAL_FILE_BYTES = 20 * 1024 * 1024
MAX_SINGLE_FILE_BYTES = 10 * 1024 * 1024
MAX_FILE_COUNT = 300
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def default_index() -> dict:
    return {
        "version": 1,
        "title": "个人网页作品仓库",
        "description": "长期维护的网页作品与资料仓库。",
        "updatedAt": now_iso(),
        "works": [],
    }


def load_index() -> dict:
    if not INDEX_FILE.exists():
        return default_index()
    try:
        data = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default_index()
    if not isinstance(data, dict):
        return default_index()
    data.setdefault("version", 1)
    data.setdefault("works", [])
    return data


def save_index(data: dict) -> None:
    data["updatedAt"] = now_iso()
    temp = INDEX_FILE.with_name(INDEX_FILE.name + ".tmp")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temp, INDEX_FILE)


def clean_rel_path(raw: object) -> PurePosixPath:
    if not isinstance(raw, str) or not raw:
        raise ValueError("文件路径不能为空")
    raw = raw.replace("\\", "/").lstrip("/")
    path = PurePosixPath(raw)
    parts = path.parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        raise ValueError("文件路径不合法")
    if any(":" in part or "\x00" in part for part in parts):
        raise ValueError("文件路径包含非法字符")
    if len(raw) > 300:
        raise ValueError("文件路径过长")
    return path


def remove_work_folder(slug: str) -> None:
    target = (WORKS_DIR / slug).resolve()
    if WORKS_DIR.resolve() not in target.parents:
        raise ValueError("作品路径不合法")
    if target.exists():
        shutil.rmtree(target)

class RepoHandler(SimpleHTTPRequestHandler):
    server_version = "WorkshopVault/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, fmt: str, *args) -> None:
        print("[%s] %s" % (self.log_date_time_string(), fmt % args), flush=True)

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status: int, message: str) -> None:
        self._json(status, {"ok": False, "error": message})

    def _read_json_body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Content-Length 不合法") from exc
        if length <= 0:
            raise ValueError("请求体为空")
        if length > MAX_BODY_BYTES:
            raise ValueError("请求体超过 28 MB 限制")
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("请求体不是合法 JSON") from exc
        if not isinstance(data, dict):
            raise ValueError("请求体必须是 JSON 对象")
        return data

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._json(HTTPStatus.OK, {"ok": True, "time": now_iso()})
            return

        if path == "/api/works":
            self._json(HTTPStatus.OK, load_index())
            return

        if path.startswith("/api/download/") and path.endswith(".zip"):
            slug = unquote(path[len("/api/download/"):-4])
            if not SLUG_RE.match(slug):
                self._error(HTTPStatus.BAD_REQUEST, "作品 slug 不合法")
                return
            folder = WORKS_DIR / slug
            if not folder.is_dir():
                self._error(HTTPStatus.NOT_FOUND, "作品不存在")
                return
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
                for item in sorted(folder.rglob("*")):
                    if item.is_file():
                        archive.write(item, item.relative_to(folder).as_posix())
            body = buffer.getvalue()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", 'attachment; filename="%s.zip"' % slug)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path.startswith("/api/works/"):
            slug = unquote(path[len("/api/works/"):])
            if not SLUG_RE.match(slug):
                self._error(HTTPStatus.BAD_REQUEST, "作品 slug 不合法")
                return
            folder = WORKS_DIR / slug
            if not folder.is_dir():
                self._error(HTTPStatus.NOT_FOUND, "作品不存在")
                return
            files = []
            for item in sorted(folder.rglob("*")):
                if item.is_file():
                    files.append({
                        "path": item.relative_to(folder).as_posix(),
                        "size": item.stat().st_size,
                    })
            self._json(HTTPStatus.OK, {"ok": True, "slug": slug, "files": files})
            return

        super().do_GET()

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/works":
            self._error(HTTPStatus.NOT_FOUND, "接口不存在")
            return
        try:
            payload = self._read_json_body()
            work = self._create_work(payload)
        except ValueError as exc:
            self._error(HTTPStatus.BAD_REQUEST, str(exc))
            return
        except FileExistsError as exc:
            self._error(HTTPStatus.CONFLICT, str(exc))
            return
        except Exception as exc:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "保存失败：" + str(exc))
            return
        self._json(HTTPStatus.OK, {"ok": True, "work": work})

    def _create_work(self, payload: dict) -> dict:
        title = str(payload.get("title", "")).strip()
        slug = str(payload.get("slug", "")).strip()
        description = str(payload.get("description", "")).strip()
        work_type = str(payload.get("type", "page")).strip() or "page"
        tags_raw = payload.get("tags", [])
        files_raw = payload.get("files", [])
        overwrite = bool(payload.get("overwrite", False))

        if not title:
            raise ValueError("作品标题不能为空")
        if len(title) > 80:
            raise ValueError("作品标题不能超过 80 个字符")
        if not SLUG_RE.match(slug):
            raise ValueError("slug 只能使用小写英文、数字和连字符，长度不超过 64")
        if len(description) > 500:
            raise ValueError("作品说明不能超过 500 个字符")
        if not isinstance(tags_raw, list):
            tags_raw = []
        tags = []
        for tag in tags_raw[:20]:
            value = str(tag).strip()
            if value and len(value) <= 32:
                tags.append(value)
        if not isinstance(files_raw, list) or not files_raw:
            raise ValueError("没有可保存的文件")
        if len(files_raw) > MAX_FILE_COUNT:
            raise ValueError("文件数量超过 300 个限制")

        entries: list[tuple[PurePosixPath, bytes]] = []
        total_bytes = 0
        for item in files_raw:
            if not isinstance(item, dict):
                raise ValueError("文件项格式不正确")
            rel = clean_rel_path(item.get("path"))
            encoded = item.get("contentBase64", "")
            if not isinstance(encoded, str) or not encoded:
                raise ValueError("文件内容为空：" + str(rel))
            try:
                content = base64.b64decode(encoded, validate=True)
            except (binascii.Error, ValueError) as exc:
                raise ValueError("文件内容不是合法 base64：" + str(rel)) from exc
            if len(content) > MAX_SINGLE_FILE_BYTES:
                raise ValueError("单个文件超过 10 MB：" + str(rel))
            total_bytes += len(content)
            if total_bytes > MAX_TOTAL_FILE_BYTES:
                raise ValueError("文件合计超过 20 MB")
            entries.append((rel, content))

        WORKS_DIR.mkdir(parents=True, exist_ok=True)
        final_dir = WORKS_DIR / slug
        if final_dir.exists() and not overwrite:
            raise FileExistsError("同名作品已存在；如需覆盖请勾选覆盖选项")

        temp_dir = WORKS_DIR / (".upload-" + uuid.uuid4().hex)
        temp_dir.mkdir(parents=True)
        try:
            for rel, content in entries:
                target = temp_dir.joinpath(*rel.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                if temp_dir.resolve() not in target.resolve().parents:
                    raise ValueError("文件路径越界")
                target.write_bytes(content)
            if final_dir.exists():
                shutil.rmtree(final_dir)
            temp_dir.rename(final_dir)
        except Exception:
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
            raise

        entry = self._pick_entry(final_dir, payload.get("entry"))
        item = {
            "slug": slug,
            "title": title,
            "description": description,
            "entry": "works/" + slug + "/" + entry,
            "type": work_type,
            "tags": tags,
            "createdAt": datetime.now().date().isoformat(),
            "sizeBytes": total_bytes,
        }
        index = load_index()
        old_works = [w for w in index.get("works", []) if w.get("slug") != slug]
        old_works.insert(0, item)
        index["works"] = old_works
        save_index(index)
        return item

    @staticmethod
    def _pick_entry(folder: Path, requested: object) -> str:
        if isinstance(requested, str) and requested:
            candidate = PurePosixPath(requested.replace("\\", "/"))
            if not candidate.is_absolute() and ".." not in candidate.parts:
                if (folder / candidate).is_file():
                    return candidate.as_posix()
        for name in ("index.html", "README.md"):
            if (folder / name).is_file():
                return name
        html_files = sorted(folder.rglob("*.html"))
        if html_files:
            return html_files[0].relative_to(folder).as_posix()
        files = sorted(p for p in folder.rglob("*") if p.is_file())
        if files:
            return files[0].relative_to(folder).as_posix()
        raise ValueError("作品目录中没有文件")

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/works/"):
            self._error(HTTPStatus.NOT_FOUND, "接口不存在")
            return
        slug = unquote(parsed.path[len("/api/works/"):])
        if not SLUG_RE.match(slug):
            self._error(HTTPStatus.BAD_REQUEST, "作品 slug 不合法")
            return
        folder = WORKS_DIR / slug
        if not folder.is_dir():
            self._error(HTTPStatus.NOT_FOUND, "作品不存在")
            return
        remove_work_folder(slug)
        index = load_index()
        index["works"] = [w for w in index.get("works", []) if w.get("slug") != slug]
        save_index(index)
        self._json(HTTPStatus.OK, {"ok": True, "deleted": slug})


def main() -> None:
    parser = argparse.ArgumentParser(description="Local personal web repository server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    WORKS_DIR.mkdir(parents=True, exist_ok=True)
    if not INDEX_FILE.exists():
        save_index(default_index())
    server = ThreadingHTTPServer((args.host, args.port), RepoHandler)
    print("Workshop vault running at http://%s:%d/" % (args.host, args.port), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
