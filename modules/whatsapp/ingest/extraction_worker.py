"""Local, read-only attachment extraction. Never executes document code."""
import hashlib
import logging
import os
import re
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import psycopg

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
ROOT=Path(os.environ.get("ATTACHMENTS_ROOT","/attachments")).resolve()
DB=os.environ["DATABASE_URL"]
VERSION="local-text-v1"
MAX_CHARS=1_000_000
MAX_XML=24*1024**2
MAX_OCR_PAGES=12
MAX_PDF_PAGES=100
POLL=30
os.umask(0o077)

def cmd(args,timeout=60):
    r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
    if r.returncode:
        raise RuntimeError(f"{Path(args[0]).name} exit {r.returncode}")
    return r.stdout.decode("utf-8",errors="replace")

def ocr(p):
    return cmd(["tesseract",str(p),"stdout","-l","por+eng","--psm","3"],timeout=60).strip()

def pdf(p):
    info=cmd(["pdfinfo",str(p)],30)
    match=re.search(r"^Pages:\s+(\d+)",info,re.M)
    if not match:
        raise ValueError("PDF page count unavailable")
    count=int(match.group(1))
    limit=min(count,MAX_PDF_PAGES)
    native=cmd(["pdftotext","-f","1","-l",str(limit),"-layout","-enc","UTF-8",str(p),"-"],90).split("\f")
    chunks=[]; used=0; missing=0
    for i in range(limit):
        t=native[i].strip() if i<len(native) else ""
        source="native"
        if sum(c.isalnum() for c in t)<30:
            if used<MAX_OCR_PAGES:
                used+=1
                try:
                    with tempfile.TemporaryDirectory() as d:
                        target=Path(d)/"page"
                        cmd(["pdftoppm","-f",str(i+1),"-l",str(i+1),"-r","160","-scale-to","2200","-gray","-png","-singlefile",str(p),str(target)],60)
                        ot=ocr(target.with_suffix(".png"))
                    if ot:
                        t=ot; source="OCR"
                    elif not t:
                        missing+=1
                except (RuntimeError,subprocess.TimeoutExpired):
                    missing+=1
            else:
                missing+=1
        if t:
            chunks.append(f"[Página {i+1} | {source}]\n{t}")
    notes=f"páginas={count}; analisadas={limit}; OCR tentado={used}; páginas sem OCR completo ou texto={missing}"
    return "\n\n".join(chunks),"pdf_native+ocr" if used else "pdf_native",notes,(limit<count or missing>0)

def tag(e): return e.tag.rsplit("}",1)[-1]

def xml(z,name):
    item=z.getinfo(name)
    if item.file_size>MAX_XML:
        raise ValueError("XML exceeds safety limit")
    data=z.read(item)
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("DTD/entity not allowed")
    return ET.fromstring(data)

def text_elements(e):
    return "".join(x.text or "" for x in e.iter() if tag(x)=="t")

def numeric_key(n):
    return int(re.search(r"(\d+)\.xml$",n).group(1))

def office(p,mime):
    with zipfile.ZipFile(p) as z:
        names=z.namelist()
        if len(names)>20000:
            raise ValueError("too many ZIP entries")
        selected=[]
        if "wordprocessingml" in mime:
            selected=[n for n in names if re.fullmatch(r"word/(document|header\d+|footer\d+|footnotes|endnotes)\.xml",n)]
        elif "presentationml" in mime:
            selected=sorted([n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml",n)],key=numeric_key)
        elif "spreadsheetml" in mime or "macroenabled" in mime:
            selected=sorted([n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml",n)],key=numeric_key)
        if not selected:
            raise ValueError("unsupported or invalid Office structure")
        if sum(z.getinfo(n).file_size for n in selected)>100*1024**2:
            raise ValueError("Office XML exceeds safety limit")
        shared=[]; sheet_names={}
        if selected[0].startswith("xl/"):
            if "xl/sharedStrings.xml" in names:
                shared=[text_elements(e) for e in xml(z,"xl/sharedStrings.xml") if tag(e)=="si"]
            if "xl/workbook.xml" in names and "xl/_rels/workbook.xml.rels" in names:
                import posixpath
                rel={e.attrib.get("Id"):posixpath.normpath(posixpath.join("xl",e.attrib.get("Target","").lstrip("/"))) if not e.attrib.get("Target","").startswith("/") else e.attrib["Target"].lstrip("/") for e in xml(z,"xl/_rels/workbook.xml.rels")}
                for e in xml(z,"xl/workbook.xml").iter():
                    if tag(e)=="sheet":
                        rid=next((v for k,v in e.attrib.items() if k.endswith("}id")),None)
                        sheet_names[rel.get(rid)]=e.attrib.get("name","")
        out=[]; total=0; partial=False
        for name in selected:
            tree=xml(z,name)
            lines=[]
            if name.startswith("xl/"):
                for row in tree.iter():
                    if tag(row)!="row": continue
                    cells=[]
                    for c in row:
                        if tag(c)!="c": continue
                        v=next((x.text for x in c if tag(x)=="v"),None)
                        f=next((x.text for x in c if tag(x)=="f"),None)
                        typ=c.attrib.get("t")
                        if typ=="s" and v is not None: v=shared[int(v)]
                        if typ=="inlineStr": v=text_elements(c)
                        if v is not None or f:
                            cells.append(c.attrib.get("r","")+"="+(v or "")+(" [fórmula: ="+f+"]" if f else ""))
                    if cells: lines.append(" | ".join(cells))
            else:
                lines=[text_elements(e) for e in tree.iter() if tag(e)=="p"]
                lines=[t for t in lines if t.strip()]
            block="["+sheet_names.get(name,name)+"]\n"+"\n".join(lines)
            out.append(block); total+=len(block)
            if total>MAX_CHARS:
                partial=True; break
        note="Texto nativo; imagens e objetos incorporados não interpretados. Planilhas: valores armazenados e fórmulas, sem recálculo ou formatação."
        return "\n\n".join(out),"office_xml",note,partial

def extract(p,mime):
    mime=mime.lower().split(";")[0].strip()
    if mime=="application/pdf": return pdf(p)
    if mime.startswith("image/"): return ocr(p),"image_ocr","OCR local por+eng; não equivale à interpretação visual.",False
    if any(x in mime for x in ("wordprocessingml","spreadsheetml","presentationml","macroenabled")): return office(p,mime)
    if mime.startswith("text/"):
        with p.open("rb") as f: data=f.read(MAX_CHARS*4+1)
        try: t=data.decode("utf-8-sig")
        except UnicodeDecodeError: t=data.decode("cp1252",errors="replace")
        return t,"plain_text","Texto bruto; sem execução de HTML ou código.",len(data)>MAX_CHARS*4
    if mime.startswith("audio/"): return None,"audio_pending","Transcrição de áudio exige modelo local separado.",False
    return None,"unsupported","Formato sem extrator habilitado.",False

def run():
    while True:
        try:
            with psycopg.connect(DB,autocommit=True) as db:
                if not db.execute("SELECT pg_try_advisory_lock(704128313)").fetchone()[0]:
                    time.sleep(POLL); continue
                rows=db.execute("""
                  SELECT a.attachment_id,a.storage_path,a.size_bytes,a.sha256,a.mime_type
                  FROM attachments a JOIN messages m USING(session,message_id)
                  WHERE a.status='archived' AND NOT m.revoked AND a.extraction_status='pending'
                  ORDER BY CASE WHEN a.mime_type='application/pdf' THEN 0
                     WHEN a.mime_type LIKE 'application/vnd.%' THEN 1
                     WHEN a.mime_type LIKE 'text/%' THEN 2
                     WHEN a.mime_type LIKE 'image/%' THEN 3 ELSE 4 END,a.attachment_id LIMIT 10
                """).fetchall()
                for aid,relative,size,digest,mime in rows:
                    try:
                        p=(ROOT/relative).resolve()
                        if not p.is_relative_to(ROOT) or not p.is_file() or p.stat().st_size!=size:
                            raise ValueError("source path or size mismatch")
                        with p.open("rb") as f:
                            if hashlib.file_digest(f,"sha256").hexdigest()!=digest: raise ValueError("source hash mismatch")
                        t,method,note,partial=extract(p,mime or "")
                        if t is None:
                            status="audio_pending" if method=="audio_pending" else "unsupported"
                        else:
                            t=t.replace("\x00","").strip()
                            partial=partial or len(t)>MAX_CHARS
                            t=t[:MAX_CHARS]
                            status="partial" if partial else "extracted" if t else "no_text"
                        db.execute("""
                          UPDATE attachments SET extracted_text=%s,extraction_status=%s,extraction_method=%s,
                          extraction_version=%s,extraction_sha256=%s,extracted_at=now(),
                          extraction_error=NULL,extraction_notes=%s WHERE attachment_id=%s
                        """,(t,status,method,VERSION,digest,note,aid))
                        logging.info("attachment=%s status=%s method=%s chars=%s",aid,status,method,len(t or ""))
                    except Exception as e:
                        err=str(e) if isinstance(e,(ValueError,RuntimeError)) else type(e).__name__
                        db.execute("UPDATE attachments SET extraction_status='failed',extraction_error=%s,extraction_version=%s,extracted_at=now() WHERE attachment_id=%s",(err[:200],VERSION,aid))
                        logging.warning("attachment=%s failed=%s",aid,err[:200])
        except Exception as e:
            logging.error("loop error=%s",type(e).__name__)
        time.sleep(2 if rows else POLL) if 'rows' in locals() else time.sleep(POLL)

if __name__=="__main__":
    run()
