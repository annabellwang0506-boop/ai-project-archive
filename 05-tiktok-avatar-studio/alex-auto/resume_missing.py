#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""resume_missing.py — 只补缺的镜头: 查询已提交任务状态, 等完成, 下载缺失片段, 合成
用法: python resume_missing.py     （服务保持开着; 等到全部完成, 无超时）
"""
import json, os, time, subprocess
from urllib.request import Request, urlopen

BASE = os.environ.get("FSV_URL", "http://127.0.0.1:8765")
OUT  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
TASKS = {  # 上次超时未完成的 task_id (镜号->task_id)  —— 可直接更新
    1: "ffa03b4c6775", 2: "2e976747c482", 3: "252f35229427", 4: "67ac8cb7be52",
    5: "6ff87c8adaeb", 6: "8876ce48b145", 7: "a781742d2205", 8: "7ae6033cd57d",
}
N = 8

def status(tid):
    with urlopen(BASE + f"/api/tasks/{tid}", timeout=30) as r:
        return json.loads(r.read().decode())

def download(tid, path):
    with urlopen(BASE + f"/api/video/{tid}", timeout=120) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)
    return len(data)

def main():
    os.makedirs(OUT, exist_ok=True)
    # 检查哪些已存在
    missing = {}
    for i in range(1, N+1):
        p = os.path.join(OUT, f"shot_{i:02d}.mp4")
        if not os.path.isfile(p) or os.path.getsize(p) < 1000:
            missing[i] = TASKS.get(i)
    if not missing:
        print("✅ output/ 已有全部 8 条，无需补漏，直接合成即可。")
    else:
        print(f"缺失镜头: {list(missing.keys())}，开始查询关联 task 并等待完成（不限时）...")
        pend = dict(missing)
        while pend:
            time.sleep(10)   # 10 秒轮询一次（免费档慢，别太频繁）
            for i, tid in list(pend.items()):
                if not tid:
                    continue
                try:
                    st = status(tid)
                except Exception:
                    continue
                s = st.get("status")
                if s == "completed":
                    out = os.path.join(OUT, f"shot_{i:02d}.mp4")
                    try:
                        n = download(tid, out)
                        print(f"  ✅ 镜{i} 补下完成 → {out} ({n//1024}KB)")
                    except Exception as e:
                        print(f"  ⚠ 镜{i} 下载失败: {e}")
                    pend.pop(i, None)
                elif s == "failed":
                    print(f"  ❌ 镜{i} 失败: {st.get('error')}")
                    pend.pop(i, None)
                # 其它状态(in_progress/queued)继续等
        print("\n补漏完成！")
    # 合成
    files = [os.path.join(OUT, f"shot_{i:02d}.mp4") for i in range(1, N+1)]
    if all(os.path.isfile(f) and os.path.getsize(f) > 1000 for f in files):
        if subprocess.run(["ffmpeg", "-version"], capture_output=True).returncode == 0:
            lst = os.path.join(OUT, "list.txt")
            with open(lst, "w", encoding="utf-8") as f:
                for fn in files:
                    f.write(f"file '{os.path.basename(fn)}'\n")
            final = os.path.join(OUT, "xihu_40s.mp4")
            r = subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                                "-i", lst, "-c", "copy", final], capture_output=True)
            if r.returncode == 0 and os.path.isfile(final):
                print(f"\n🎉 已拼接成片: {final} ({(os.path.getsize(final)//1024)}KB)")
            else:
                r2 = subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                                     "-i", lst, "-c:v", "libx264", "-preset", "fast",
                                     "-crf", "23", "-pix_fmt", "yuv420p", final],
                                    capture_output=True)
                if r2.returncode == 0 and os.path.isfile(final):
                    print(f"\n🎉 已拼接成片(重编码): {final} ({(os.path.getsize(final)//1024)}KB)")
                else:
                    print("合成失败，请手动用剪映拼接 output/ 下的 8 条。")
        else:
            print("\n未检测到 ffmpeg：用剪映拼接 output/ 下 8 条（每条5s=40s）。")
    else:
        print("\n仍有片段缺失，列一下 output/：")
        for i in range(1, N+1):
            p = os.path.join(OUT, f"shot_{i:02d}.mp4")
            print("  ", p, "存在" if os.path.isfile(p) else "缺失")

if __name__ == "__main__":
    main()
