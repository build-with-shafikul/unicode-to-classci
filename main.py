# -*- coding: utf-8 -*-
"""
FastAPI backend  –  Unicode Bangla  ->  Bijoy Classic (SutonnyMJ)  ->  Word (.docx)

Routes
  GET  /             ->  index.html (UI)
  POST /api/convert  ->  { "output": "<Bijoy text>", "missing": [...] }
  POST /api/docx     ->  .docx file download

কনভার্টারের আসল কাজ txt_to_bijoy_docx.py ফাইলে (সেটা অপরিবর্তিত)।
Vercel এ entrypoint: main.py  (ভেতরে `app` নামের FastAPI অবজেক্ট)।
"""
import io
import re
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response
from pydantic import BaseModel

import txt_to_bijoy_docx as conv

BASE_DIR = Path(__file__).resolve().parent
MAX_CHARS = 300_000          # Vercel এর রিকোয়েস্ট সাইজ সীমার ভেতরে থাকার জন্য
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

app = FastAPI(title="Unicode → Bijoy Classic")
_lock = threading.Lock()     # conv.fallback_log একটাই গ্লোবাল, তাই একসাথে একটাই কনভার্সন


class TextIn(BaseModel):
    text: str
    filename: str | None = None


# --------------------------------------------------------------------------- helpers
def _check(text: str) -> str:
    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="টেক্সট খালি।")
    if len(text) > MAX_CHARS:
        raise HTTPException(status_code=413, detail=f"টেক্সট অনেক বড় (সর্বোচ্চ {MAX_CHARS:,} অক্ষর)।")
    return text


def _convert(text: str):
    """Returns (lines, missing) where lines = list of run-items per line."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u0644\u0627", "\u09b2\u09be")      # স্ট্রে আরবি لا -> লা
    with _lock:
        conv.fallback_log.clear()
        lines = [conv.line_to_items(line) for line in text.split("\n")]
        missing = [{"unicode": k, "bijoy": v} for k, v in conv.fallback_log.items()]
    return lines, missing


def _plain(items) -> str:
    """একটা লাইনের রান-আইটেম থেকে সাধারণ টেক্সট (ভগ্নাংশ হলে (লব/হর))।"""
    out = []
    for payload, kind in items:
        if kind == "frac":
            num, den = payload
            out.append("(" + "".join(t for t, _ in num) + "/" + "".join(t for t, _ in den) + ")")
        else:
            out.append(payload)
    return "".join(out)


def _safe_name(name: str | None) -> str:
    base = re.sub(r"\.[^.]*$", "", name or "")
    base = re.sub(r"[^A-Za-z0-9_-]+", "", base)
    return (base or "bijoy") + "_bijoy.docx"


# --------------------------------------------------------------------------- routes
@app.get("/", response_class=HTMLResponse)
def home():
    return HTMLResponse((BASE_DIR / "index.html").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- static / SEO
STATIC_FILES = {
    "/favicon.ico": ("images/unicode-to-classic.ico", "image/x-icon"),
    "/unicode-to-classic.ico": ("images/unicode-to-classic.ico", "image/x-icon"),
    "/unicode-to-classic.svg": ("images/unicode-to-classic.svg", "image/svg+xml"),
    "/unicode-to-classci.png": ("images/unicode-to-classci.png", "image/png"),
    "/robots.txt": ("robots.txt", "text/plain; charset=utf-8"),
    "/sitemap.xml": ("sitemap.xml", "application/xml; charset=utf-8"),
}


def _serve(relpath: str, media_type: str):
    path = BASE_DIR / relpath
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(path, media_type=media_type)


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return _serve(*STATIC_FILES["/favicon.ico"])


@app.get("/unicode-to-classic.ico", include_in_schema=False)
def icon_ico():
    return _serve(*STATIC_FILES["/unicode-to-classic.ico"])


@app.get("/unicode-to-classic.svg", include_in_schema=False)
def icon_svg():
    return _serve(*STATIC_FILES["/unicode-to-classic.svg"])


@app.get("/unicode-to-classci.png", include_in_schema=False)
def icon_png():
    return _serve(*STATIC_FILES["/unicode-to-classci.png"])


@app.get("/robots.txt", include_in_schema=False)
def robots():
    return _serve(*STATIC_FILES["/robots.txt"])


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap():
    return _serve(*STATIC_FILES["/sitemap.xml"])


@app.post("/api/convert")
def api_convert(body: TextIn):
    lines, missing = _convert(_check(body.text))
    return {"output": "\n".join(_plain(items) for items in lines), "missing": missing}


@app.post("/api/docx")
def api_docx(body: TextIn):
    lines, _ = _convert(_check(body.text))
    buf = io.BytesIO()
    conv.build_docx(lines, buf)
    return Response(
        content=buf.getvalue(),
        media_type=DOCX_MIME,
        headers={"Content-Disposition": f'attachment; filename="{_safe_name(body.filename)}"'},
    )
