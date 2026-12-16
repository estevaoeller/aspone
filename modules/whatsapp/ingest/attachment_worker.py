"""Read-only WAHA API client; archive selected live attachments outside WAHA cache."""
import hashlib
import json
import logging
import os
import re
import shutil
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlsplit, unquote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from zoneinfo import ZoneInfo
import psycopg

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
DB = os.environ["DATABASE_URL"]
BASE = os.environ["WAHA_BASE_URL"].rstrip("/")
KEY = Path(os.environ["WAHA_API_KEY_FILE"]).read_text().strip()
ROOT = Path(os.environ.get("ATTACHMENTS_ROOT", "/data/attachments")).resolve()
SINCE = os.environ["ATTACHMENTS_SINCE"]
MAX = int(os.environ.get("ATTACHMENTS_MAX_BYTES", str(100 * 1024**2)))
RESERVE = int(os.environ.get("ATTACHMENTS_RESERVE_BYTES", str(5 * 1024**3)))
POLL = int(os.environ.get("ATTACHMENTS_POLL_SECONDS", "30"))
TZ = ZoneInfo("America/Sao_Paulo")
os.umask(0o077)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

OPENER = build_opener(NoRedirect())

def get(path):
    return OPENER.open(Request(BASE + path, headers={"X-Api-Key": KEY}), timeout=35)

def media_path(url, session):
    path = unquote(urlsplit(url).path)
    if not re.fullmatch(r"/api/files/" + re.escape(session) + r"/[A-Za-z0-9_.-]+", path):
        raise ValueError("unexpected media URL path")
    if path.rsplit("/", 1)[1] in (".", ".."):
        raise ValueError("invalid media filename")
    return path

def kind_for(mime):
    category = mime.split("/", 1)[0].lower()
    return {"image": "images", "audio": "audio", "application": "documents", "text": "documents"}.get(category)

def seed(db):
    with db.transaction():
        db.execute("""
            INSERT INTO attachments(session,message_id,filename,mime_type)
            SELECT session,message_id,media->>'filename',media->>'mimetype'
            FROM messages WHERE has_media AND NOT revoked AND sent_at >= %s::timestamptz
              AND session LIKE 'session_%%' AND message_id ~ '^(true|false)_'
              AND split_part(lower(coalesce(media->>'mimetype','')),'/',1) IN ('image','audio','application','text')
            ON CONFLICT(session,message_id,attachment_index) DO NOTHING
        """, (SINCE,))

def next_job(db):
    return db.execute("""
        SELECT a.attachment_id,a.session,a.message_id,m.conversation_id,m.sent_at,
               a.attempts,m.media,a.mime_type,a.filename,m.revoked
        FROM attachments a JOIN messages m USING(session,message_id)
        WHERE a.status IN ('pending','retry') AND a.next_attempt_at <= now()
        ORDER BY a.created_at,a.attachment_id LIMIT 1
    """).fetchone()

def archive(row):
    aid, session, mid, chat, sent_at, attempts, meta, mime, filename, revoked = row
    if revoked:
        return ("skipped", "message revoked")
    if shutil.disk_usage(ROOT).free < RESERVE + MAX:
        raise OSError("free space below reserve")
    meta = meta or {}
    response = None
    path = None
    if meta.get("url"):
        try:
            path = media_path(meta["url"], session)
            response = get(path)
        except (OSError, ValueError):
            response = None
    if response is None:
        endpoint = "/api/" + quote(session, safe="") + "/chats/" + quote(chat, safe="") + "/messages/" + quote(mid, safe="") + "?downloadMedia=true"
        with get(endpoint) as r:
            info = json.load(r)
        if info.get("id") != mid:
            raise ValueError("WAHA returned different message id")
        media = info.get("media") or {}
        if not media.get("url"):
            raise ValueError("WAHA returned no media URL")
        path = media_path(media["url"], session)
        mime = media.get("mimetype") or mime
        filename = media.get("filename") or filename
        response = get(path)
    mime = mime or meta.get("mimetype") or ""
    bucket = kind_for(mime)
    if not bucket:
        response.close()
        return ("skipped", "MIME outside configured scope")
    filename = filename or path.rsplit("/", 1)[1]
    ext = Path(path).suffix.lower()
    if not re.fullmatch(r"\.[a-z0-9]{1,10}", ext):
        ext = ".bin"
    token = hashlib.sha256((session + "\0" + mid + "\0" + "0").encode()).hexdigest()
    relative = Path(sent_at.astimezone(TZ).strftime("%Y/%m")) / bucket / (token + ext)
    dest = ROOT / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    h = hashlib.sha256()
    total = 0
    try:
        with response as r, tmp.open("wb") as f:
            ct = r.headers.get_content_type()
            if ct in ("text/html", "application/json") and mime.split(";")[0].strip() != ct:
                raise ValueError("unexpected response content type")
            declared = r.headers.get("Content-Length")
            if declared and int(declared) > MAX:
                raise ValueError("file exceeds configured size limit")
            while chunk := r.read(1024 * 1024):
                total += len(chunk)
                if total > MAX:
                    raise ValueError("file exceeds configured size limit")
                if shutil.disk_usage(ROOT).free < RESERVE:
                    raise OSError("free space below reserve")
                h.update(chunk)
                f.write(chunk)
            if not total or (declared and int(declared) != total):
                raise ValueError("empty or incomplete media")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)
    return ("archived", filename, mime, relative.as_posix(), total, h.hexdigest())

def run():
    ROOT.mkdir(parents=True, exist_ok=True)
    while True:
        try:
            with psycopg.connect(DB, autocommit=True) as db:
                if not db.execute("SELECT pg_try_advisory_lock(704128312)").fetchone()[0]:
                    time.sleep(POLL)
                    continue
                seed(db)
                for _ in range(20):
                    row = next_job(db)
                    if row is None:
                        break
                    aid, *rest = row
                    try:
                        result = archive(row)
                        if result[0] == "archived":
                            db.execute("""
                                UPDATE attachments SET status='archived',filename=%s,mime_type=%s,
                                  storage_path=%s,size_bytes=%s,sha256=%s,downloaded_at=now(),
                                  attempts=attempts+1,last_error=NULL WHERE attachment_id=%s
                            """, (*result[1:], aid))
                            logging.info("archived attachment=%s bytes=%s", aid, result[4])
                        else:
                            db.execute("UPDATE attachments SET status='skipped',last_error=%s WHERE attachment_id=%s", (result[1],aid))
                    except Exception as e:
                        # Avoid URLs/credentials/message content in logs and error records.
                        error = str(e) if isinstance(e, ValueError) else type(e).__name__
                        if isinstance(e, OSError) and "reserve" in str(e):
                            error = "free space below reserve"
                        attempts = row[5] + 1
                        status = "failed" if attempts >= 5 else "retry"
                        db.execute("""
                            UPDATE attachments SET status=%s,attempts=%s,last_error=%s,
                              next_attempt_at=now()+make_interval(secs=>%s) WHERE attachment_id=%s
                        """, (status, attempts, error[:200], min(3600, 60 * 2**attempts), aid))
                        logging.warning("attachment=%s status=%s error=%s",aid,status,error[:200])
        except Exception as e:
            logging.error("worker loop error=%s",type(e).__name__)
        time.sleep(POLL)

if __name__ == "__main__":
    run()
