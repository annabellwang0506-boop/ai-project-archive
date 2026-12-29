#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
batch_8_shots.py — 西湖 40s : 批量生成 8 条 5 秒画面片段 (9:16) → 下载 → 可选拼接
用法(Windows):  cd C:\\alex-auto  &&  python batch_8_shots.py
没有外部依赖(只用 Python 标准库)。服务需已启动: npx free-short-video
"""
import json, os, sys, time, uuid, subprocess
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = os.environ.get("FSV_URL", "http://127.0.0.1:8765")
OUT  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

# ========== 8 个镜头的纯画面描述(中文, 无台词, 9:16) ==========
SHOTS = [
    "西湖清晨，湖面薄雾缭绕，远处青山如黛层层叠叠，晨光柔和穿透薄雾，湖面如镜，镜头缓慢推进，氛围静谧空灵。",
    "西湖断桥横卧于雾中湖面，桥拱倒映水中，岸边垂柳轻拂，雾气在桥洞间流动，镜头缓慢横移，桥与倒影对称美。",
    "一位穿传统汉服的年轻女子缓缓行走在湖边长堤上，衣袂轻扬，晨光在她身后形成柔光轮廓，镜头跟随慢移，画面唯美安静。",
    "西湖畔柳树下几位老人围坐石桌下棋，神态专注，阳光透过树叶洒下斑驳光影，镜头以旁观视角缓慢靠近，生活气息浓郁。",
    "湖边长桌上一只青瓷茶杯，龙井绿茶汤色清亮，热气袅袅升腾，背景虚化的湖面与远处亭台，镜头缓慢推近，氛围宁静温暖。",
    "西湖边古亭一角，飞檐翘角，远处群山与湖面在薄雾中若隐若现，镜头缓慢上摇，展现传统建筑与自然山水的融合。",
    "黄昏时分夕阳将湖面染成金色，波光粼粼，远处山影与塔影剪影清晰，镜头缓缓横移扫过水面，温暖宁静。",
    "夜幕降临，西湖畔亭台楼阁次第亮起暖黄灯火，湖面倒映灯光点点，夜色温柔，镜头缓慢拉远定格成静谧的水墨夜景。",
]

RES = "768x1152"   # 9:16 竖版
DUR = "5"          # 每条 5 秒
MODE = "t2v"

def submit(prompt):
    boundary = "----fsv" + uuid.uuid4().hex
    def field(name, val):
        return (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n").encode()
    body = (field("prompt", prompt) + field("mode", MODE) +
            field("duration", DUR) + field("resolution", RES) +
            f"--{boundary}--\r\n".encode())
    req = Request(BASE + "/api/tasks/simple", data=body, method="POST",
                  headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def status(task_id):
    with urlopen(BASE + f"/api/tasks/{task_id}", timeout=30) as r:
        return json.loads(r.read().decode())

def download(task_id, path):
    with urlopen(BASE + f"/api/video/{task_id}", timeout=120) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)
    return len(data)

def main():
    os.makedirs(OUT, exist_ok=True)
    print(f"[AI 出片] 基地: {BASE}  模式: {MODE}  时长: {DUR}s  分辨率: {RES}")
    print(f"[AI 出片] 将批量生成 {len(SHOTS)} 条画面片段 → 输出到 {OUT}\n")

    ids = []
    for i, p in enumerate(SHOTS, 1):
        for attempt in range(8):           # 429 限流自动重试
            try:
                r = submit(p)
                ids.append((i, r["task_id"]))          # 二元组: (镜号, task_id)
                print(f"  ✓ 镜{i} 已提交 (task={r['task_id']})  {p[:12]}...")
                break
            except HTTPError as e:
                if e.code == 429:
                    time.sleep(8); continue
                print(f"  ✗ 镜{i} 提交失败 HTTP{e.code}，跳过（可重跑续传）"); break
            except Exception as e:
                print(f"  ✗ 镜{i} 提交异常: {e}"); time.sleep(3); continue
        time.sleep(2)   # 错开发送

    print(f"\n共提交 {len(ids)} 条，开始轮询生成结果（免费限流会自动等待）...\n")
    pending = dict(ids)
    waits = 0
    while pending and waits < 80:            # 上限约 8 分钟，防僵死
        time.sleep(6); waits += 1
        for i, tid in list(pending.items()):
            try:
                st = status(tid)
            except Exception:
                continue
            st_st = st.get("status")
            if st_st == "completed":
                out = os.path.join(OUT, f"shot_{i:02d}.mp4")
                try:
                    n = download(tid, out)
                    print(f"  ✅ 镜{i} 完成 → {out} ({n//1024}KB)")
                except Exception as e:
                    print(f"  ⚠ 镜{i} 下载失败: {e}")
                pending.pop((i, tid), None)   # 安全删除，绝不 KeyError
            elif st_st == "failed":
                print(f"  ❌ 镜{i} 失败: {st.get('error')}")
                pending.pop((i, tid), None)
    if pending:
        print("⚠ 部分任务超时未完成:", {i: t for i, t in pending.items()})
    print("\n全部完成！")

    # ===== 可选: 自动拼接 40s (需要系统有 ffmpeg；没有就提示手动拼) =====
    files = [os.path.join(OUT, f"shot_{i:02d}.mp4") for i in range(1, len(SHOTS)+1)]
    if all(os.path.isfile(f) for f in files):
        if subprocess.run(["ffmpeg", "-version"], capture_output=True).returncode == 0:
            lst = os.path.join(OUT, "list.txt")
            with open(lst, "w", encoding="utf-8") as f:
                for fn in files:
                    f.write(f"file '{os.path.basename(fn)}'\n")
            final = os.path.join(OUT, "xihu_40s.mp4")
            subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                            "-i", lst, "-c", "copy", final], check=True)
            print(f"\n🎉 已拼接成片: {final}")
        else:
            print("\n📌 未检测到 ffmpeg：请用剪映把 output/ 下 8 条按顺序拼接(每条5s=40s)")
    else:
        print("\n📌 部分片段缺失，请检查 output/")

if __name__ == "__main__":
    main()
