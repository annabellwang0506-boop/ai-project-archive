#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 数字人口播视频生成流水线 v0（零 GPU 成本版）
=================================================
流程：文案 → EdgeTTS 语音(免费) + 词级时间戳 → 自动 SRT 字幕
      → ffmpeg 合成竖屏口播视频（缓慢推近 + 字幕 + 「AI生成」显式标识水印）

用法：
  python3 make_video.py --script 文案.txt --avatar avatar.png --out demo.mp4

常用参数：
  --voice zh-CN-XiaoxiaoNeural   音色；男声换 zh-CN-YunxiNeural / zh-CN-YunjianNeural
  --rate "+6%"                    语速（可加可减）
  --width 1080 --height 1920     输出分辨率（默认抖音/视频号竖屏）
  --label "AI生成"                显式 AI 标识水印文字；传 "" 关闭（国内合规默认开启）
  --srt demo.srt                 同时导出字幕文件
依赖：pip install edge-tts；系统需有 ffmpeg（含 libass）和中文字体。
"""
import argparse
import asyncio
import math
import os
import re
import subprocess
import sys

# ---------- CLI ----------

def parse_args():
    p = argparse.ArgumentParser(description="AI 数字人口播视频生成（文案进、成片出）")
    p.add_argument("--script", required=True, help="文案 txt 路径")
    p.add_argument("--avatar", required=True, help="数字人形象图 png/jpg")
    p.add_argument("--out", default="out.mp4", help="输出视频路径")
    p.add_argument("--voice", default="zh-CN-XiaoxiaoNeural", help="EdgeTTS 音色")
    p.add_argument("--rate", default="+0%", help="语速，如 +8%% / -5%%")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--fps", type=int, default=25)
    p.add_argument("--label", default="AI生成", help="显式AI标识；空字符串关闭")
    p.add_argument("--srt", default="", help="可选：导出 SRT 字幕路径")
    p.add_argument("--no-zoom", action="store_true", help="关闭缓慢推近效果")
    return p.parse_args()

# ---------- 文案 ----------

def load_script(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return re.sub(r"\s+", "", text).strip()

# ---------- TTS ----------

async def tts(text: str, voice: str, rate: str):
    """返回 (audio_bytes, words)；words=[(offset_ms, dur_ms, word), ...]"""
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate)
    audio = bytearray()
    raw_words = []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            raw_words.append((int(chunk["offset"]), int(chunk["duration"]), chunk["text"]))
    return bytes(audio), raw_words

def audio_duration_ms(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out) * 1000.0

def calibrate(words_raw, audio_ms):
    """EdgeTTS 不同版本 offset 单位不同（100ns / 微秒），用总时长自动校准。"""
    if not words_raw:
        return []
    end_raw = max(o + d for o, d, _ in words_raw)
    scale = None
    for div in (1e4, 1e6):
        if abs(end_raw / div - audio_ms) <= max(800.0, audio_ms * 0.08):
            scale = div
            break
    if scale is None:
        scale = 1e4
    return [(o / scale, d / scale, t) for o, d, t in words_raw]

# ---------- 字幕分段 ----------

PUNCT_BREAK = "。！？；!?.；"
PUNCT_SOFT = "，、：,:—…～~"

def group_cues(words, max_len=15, min_len=5):
    """把词级时间戳聚合成可读字幕条：优先在标点断句，其次按长度截断。"""
    cues, buf = [], []
    for off, dur, w in words:
        buf.append((off, dur, w))
        cur = "".join(x[2] for x in buf)
        hit = w[-1] in PUNCT_BREAK or w[-1] in PUNCT_SOFT
        if (hit and len(cur) >= min_len) or len(cur) >= max_len:
            cues.append(buf)
            buf = []
    if buf:
        cues.append(buf)
    out = []
    for c in cues:
        s = c[0][0]
        e = max(x[0] + x[1] for x in c)
        t = "".join(x[2] for x in c).strip(PUNCT_SOFT)
        if e - s < 600:
            e = s + 600
        out.append([s, e, t])
    # 相邻不重叠
    for i in range(len(out) - 1):
        if out[i][1] > out[i + 1][0]:
            mid = (out[i][1] + out[i + 1][0]) / 2
            out[i][1] = mid
            out[i + 1][0] = mid
    return out

def fallback_cues(text, audio_ms, per=14):
    """拿不到词级时间戳时：按字数均匀铺时间轴。"""
    chunks = [text[i:i + per] for i in range(0, len(text), per)] or [text]
    total = sum(len(c) for c in chunks)
    t, out = 0.0, []
    for c in chunks:
        d = audio_ms * len(c) / total
        out.append([t, t + max(d, 600), c])
        t += d
    return out

def fmt_ts(ms: float) -> str:
    ms = max(0, int(ms))
    h, ms = ms // 3600000, ms % 3600000
    m, ms = ms // 60000, ms % 60000
    s, mmm = ms // 1000, ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{mmm:03d}"

def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (s, e, t) in enumerate(cues, 1):
            f.write(f"{i}\n{fmt_ts(s)} --> {fmt_ts(e)}\n{t}\n\n")

# ---------- ffmpeg 合成 ----------

def probe_font():
    for c in ("Noto Sans CJK SC", "WenQuanYi Micro Hei", "Droid Sans Fallback"):
        return c  # libass 走 fontconfig 按名称匹配，默认首选
    return "sans-serif"

def build_video(args, srt_path, audio_path, fontfile):
    dur = audio_duration_ms(audio_path)
    frames = int(math.ceil(dur / 1000 * args.fps)) + 2
    W, H = args.width, args.height
    font = probe_font()

    zoom = "" if args.no_zoom else (
        f"zoompan=z='1+0.00013*on':"
        f"x='iw/2-(iw/zoom/2)':y='ih*0.33-(ih*0.33/zoom)':"
        f"d={frames}:s={W}x{H}:fps={args.fps},"
    )
    vf = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},{zoom}setsar=1,"
        f"subtitles={srt_path}:force_style='FontName={font},Bold=1,FontSize=17,"
        f"PrimaryColour=&H00FFFFFF,OutlineColour=&H25201A,BackColour=&H60000000,"
        f"BorderStyle=1,Outline=2,Shadow=1,Spacing=0.6,MarginV=64'"
    )
    if args.label:
        esc = args.label.replace(":", r"\:").replace("'", r"\'")
        vf += (
            f",drawtext=fontfile={fontfile}:text='{esc}':fontsize={max(18, int(32*W/1080))}:fontcolor=white@0.92:"
            f"box=1:boxcolor=black@0.30:boxborderw=10:x=w-tw-30:y=30"
        )
    vf += "[v]"

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-i", args.avatar, "-i", audio_path,
           "-filter_complex", vf, "-map", "[v]", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-movflags", "+faststart", args.out]
    subprocess.run(cmd, check=True)

# ---------- main ----------

def main():
    args = parse_args()
    for dep, how in (("ffmpeg", "sudo apt-get install -y ffmpeg"), ("ffprobe", "随 ffmpeg 一起安装")):
        if not subprocess.run(["which", dep], capture_output=True).returncode == 0:
            sys.exit(f"缺少 {dep}，请先安装：{how}")
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("缺少 edge-tts：pip install edge-tts")

    text = load_script(args.script)
    if not text:
        sys.exit("文案为空")
    print(f"[1/4] 文案 {len(text)} 字，音色 {args.voice} …")
    audio, raw_words = asyncio.run(tts(text, args.voice, args.rate))

    tmp_audio = args.out + ".tmp.mp3"
    with open(tmp_audio, "wb") as f:
        f.write(audio)
    audio_ms = audio_duration_ms(tmp_audio)
    words = calibrate(raw_words, audio_ms)
    cues = group_cues(words) if words else fallback_cues(text, audio_ms)
    print(f"[2/4] 语音 {audio_ms/1000:.1f}s，字幕 {len(cues)} 条")

    srt_path = args.srt or (args.out + ".srt")
    write_srt(cues, srt_path)
    print(f"[3/4] 字幕 → {srt_path}")

    fontfile = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    if not os.path.exists(fontfile):
        fontfile = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
    build_video(args, srt_path, tmp_audio, fontfile)
    os.remove(tmp_audio)
    print(f"[4/4] 成片 → {args.out}")

if __name__ == "__main__":
    main()
