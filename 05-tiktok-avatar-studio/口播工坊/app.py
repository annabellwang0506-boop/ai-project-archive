#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
口播工坊 v0 — 自助数字人口播视频生成站（单机可跑，CPU 即可）
=============================================================
产品流程：
  用户打开网站 → 粘贴文案/选音色 → 免费生成 480P 预览（每浏览器一次）
  → 付费购买卡密 → 输入卡密 → 自动生成 1080P 高清成片 → 页面直接播放/下载

收款模式（个人最快路径）：卡密 + 发卡平台自动发货（见 README）
  本地生成卡密：python3 manage.py gen --n 10 --uses 1

运行：
  python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
"""
import asyncio
import os
import queue
import re
import sqlite3
import threading
import time
import uuid
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import make_video as mv

ROOT = os.path.dirname(os.path.abspath(__file__))
JOBS_DIR = os.path.join(ROOT, "jobs")
DB_PATH = os.path.join(ROOT, "data.db")
os.makedirs(JOBS_DIR, exist_ok=True)
AVATAR_PATH = os.path.join(ROOT, "avatar.png")

app = FastAPI(title="口播工坊", docs_url=None, redoc_url=None)

VOICES = {
    "zh-CN-XiaoxiaoNeural": ("晓晓", "女 · 温暖亲和"),
    "zh-CN-XiaoyiNeural": ("晓伊", "女 · 年轻活力"),
    "zh-CN-YunxiNeural": ("云希", "男 · 年轻清亮"),
    "zh-CN-YunjianNeural": ("云健", "男 · 沉稳磁性"),
    "zh-CN-YunyangNeural": ("云扬", "男 · 专业新闻"),
}
TRIAL_MAX_CHARS = 120
PAID_MAX_CHARS = 600
TRIAL_SIZE = (480, 854)
HD_SIZE = (1080, 1920)

# ---------------- DB ----------------

def db():
    con = sqlite3.connect(DB_PATH, timeout=15)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS codes(
            code TEXT PRIMARY KEY, uses_left INTEGER NOT NULL DEFAULT 1,
            created REAL NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS jobs(
            id TEXT PRIMARY KEY, kind TEXT NOT NULL, script TEXT NOT NULL,
            voice TEXT NOT NULL, rate TEXT NOT NULL, code TEXT,
            status TEXT NOT NULL DEFAULT 'queued', stage TEXT DEFAULT '',
            progress INTEGER DEFAULT 0, video TEXT, srt TEXT, error TEXT,
            created REAL NOT NULL, finished REAL)""")

# ---------------- 生成 worker（单并发，队列排队） ----------------

Q: "queue.Queue[str]" = queue.Queue()

def set_job(jid, **fields):
    with db() as con:
        cols = ", ".join(f"{k}=?" for k in fields)
        con.execute(f"UPDATE jobs SET {cols} WHERE id=?", (*fields.values(), jid))

def get_job(jid):
    with db() as con:
        return con.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()

def run_job(jid: str):
    job = get_job(jid)
    if not job or job["status"] == "done":
        return
    try:
        set_job(jid, status="running", stage="配音合成中（TTS）", progress=12)
        audio, raw_words = asyncio.run(mv.tts(job["script"], job["voice"], job["rate"]))
        audio_path = os.path.join(JOBS_DIR, jid + ".tmp.mp3")
        with open(audio_path, "wb") as f:
            f.write(audio)
        audio_ms = mv.audio_duration_ms(audio_path)

        set_job(jid, stage="字幕时间轴对齐中", progress=38)
        words = mv.calibrate(raw_words, audio_ms)
        cues = mv.group_cues(words) if words else mv.fallback_cues(job["script"], audio_ms)
        srt_path = os.path.join(JOBS_DIR, jid + ".srt")
        mv.write_srt(cues, srt_path)

        w, h = TRIAL_SIZE if job["kind"] == "trial" else HD_SIZE
        label = "AI生成·预览" if job["kind"] == "trial" else "AI生成"
        set_job(jid, stage="视频渲染中（约 1 分钟）", progress=62)
        ns = SimpleNamespace(width=w, height=h, fps=25, label=label,
                             out=os.path.join(JOBS_DIR, jid + ".mp4"), no_zoom=False,
                             avatar=AVATAR_PATH)
        fontfile = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
        if not os.path.exists(fontfile):
            fontfile = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
        mv.build_video(ns, srt_path, audio_path, fontfile)
        os.remove(audio_path)

        set_job(jid, status="done", stage="完成", progress=100,
                video="/media/" + jid + ".mp4", srt="/media/" + jid + ".srt",
                finished=time.time())
    except Exception as e:  # 生成失败：退还卡密次数
        if job["code"]:
            with db() as con:
                con.execute("UPDATE codes SET uses_left=uses_left+1 WHERE code=?", (job["code"],))
        set_job(jid, status="error", stage="生成失败", error=f"{type(e).__name__}: {e}",
                finished=time.time())

def worker():
    while True:
        run_job(Q.get())

threading.Thread(target=worker, daemon=True).start()

# ---------------- API ----------------

class GenIn(BaseModel):
    script: str
    voice: str = "zh-CN-XiaoxiaoNeural"
    rate: str = "+0%"
    code: str = ""

class CodeIn(BaseModel):
    code: str

def check_script(script: str, limit: int):
    s = re.sub(r"\s+", "", script or "").strip()
    if len(s) < 10:
        raise HTTPException(400, "文案太短：至少 10 个字")
    if len(s) > limit:
        raise HTTPException(400, f"文案超长：最多 {limit} 字，当前 {len(s)} 字")
    return s

def check_voice(v: str):
    if v not in VOICES:
        raise HTTPException(400, "音色不存在")
    return v

def create_job(kind, script, voice, rate, code=None):
    jid = uuid.uuid4().hex[:12]
    with db() as con:
        con.execute("INSERT INTO jobs(id,kind,script,voice,rate,code,created) VALUES(?,?,?,?,?,?,?)",
                    (jid, kind, script, voice, rate, code, time.time()))
    Q.put(jid)
    return jid

@app.post("/api/trial")
def api_trial(inp: GenIn, request: Request, response: Response):
    prev = request.cookies.get("trial_job")
    if prev and re.fullmatch(r"[a-f0-9]{12}", prev):
        j = get_job(prev)
        if j and j["status"] != "error":
            raise HTTPException(429, "免费预览已使用过，请用卡密生成高清版")
    script = check_script(inp.script, TRIAL_MAX_CHARS)
    voice = check_voice(inp.voice)
    jid = create_job("trial", script, voice, inp.rate)
    response.set_cookie("trial_job", jid, max_age=60 * 60 * 24 * 30, httponly=True, samesite="lax")
    return {"ok": True, "job_id": jid}

@app.post("/api/generate")
def api_generate(inp: GenIn):
    script = check_script(inp.script, PAID_MAX_CHARS)
    voice = check_voice(inp.voice)
    code = (inp.code or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9\-]{6,32}", code):
        raise HTTPException(400, "卡密格式不对")
    with db() as con:
        cur = con.execute("UPDATE codes SET uses_left=uses_left-1 WHERE code=? AND uses_left>0", (code,))
        if cur.rowcount == 0:
            raise HTTPException(402, "卡密无效或次数已用完，请检查后重试")
        uses_left = con.execute("SELECT uses_left FROM codes WHERE code=?", (code,)).fetchone()[0]
    jid = create_job("hd", script, voice, inp.rate, code)
    return {"ok": True, "job_id": jid, "uses_left": uses_left}

@app.post("/api/verify-code")
def api_verify(inp: CodeIn):
    code = (inp.code or "").strip().upper()
    with db() as con:
        row = con.execute("SELECT uses_left FROM codes WHERE code=?", (code,)).fetchone()
    if not row:
        return {"valid": False, "uses_left": 0}
    return {"valid": row[0] > 0, "uses_left": row[0]}

@app.get("/api/job/{jid}")
def api_job(jid: str):
    if not re.fullmatch(r"[a-f0-9]{12}", jid):
        raise HTTPException(400, "任务 ID 不合法")
    j = get_job(jid)
    if not j:
        raise HTTPException(404, "任务不存在")
    out = {"status": j["status"], "stage": j["stage"], "progress": j["progress"],
           "error": j["error"]}
    if j["status"] == "done":
        out["video_url"] = j["video"]
        out["srt_url"] = j["srt"]
        out["seconds"] = round((j["finished"] or 0) - j["created"], 1)
    return out

@app.get("/api/health")
def api_health():
    return {"ok": True, "queue": Q.qsize()}

@app.get("/media/{name}")
def media(name: str):
    if not re.fullmatch(r"[a-f0-9]{12}\.(mp4|srt)", name):
        raise HTTPException(400, "文件名不合法")
    path = os.path.join(JOBS_DIR, name)
    if not os.path.exists(path):
        raise HTTPException(404, "文件不存在")
    return FileResponse(path, filename=name)

@app.get("/")
def index():
    return FileResponse(os.path.join(ROOT, "static", "index.html"))

app.mount("/static", StaticFiles(directory=os.path.join(ROOT, "static")), name="static")

init_db()
