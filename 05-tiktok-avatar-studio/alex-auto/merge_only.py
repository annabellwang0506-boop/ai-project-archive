#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""merge_only.py — 只把 output/ 下的 shot_01..08.mp4 按顺序拼成 40s 成片（无需重新生成）
用法: python merge_only.py     （需已装 ffmpeg；10 秒以内跑完）
"""
import os, subprocess, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
N = 8

def main():
    files = [os.path.join(OUT, f"shot_{i:02d}.mp4") for i in range(1, N+1)]
    missing = [f for f in files if not os.path.isfile(f)]
    if missing:
        print("缺少片段:")
        for f in missing: print("  ", f)
        print("请先运行 batch_8_shots.py 生成全部 8 条。")
        sys.exit(1)
    if subprocess.run(["ffmpeg","-version"], capture_output=True).returncode != 0:
        print("未检测到 ffmpeg。Windows 安装: 下载 https://www.gyan.dev/ffmpeg/builds/ 解压后把 bin 加入 PATH，或告诉我帮你装。")
        sys.exit(1)
    lst = os.path.join(OUT, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for fn in files:
            f.write(f"file '{os.path.basename(fn)}'\n")
    final = os.path.join(OUT, "xihu_40s.mp4")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", final]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0 and os.path.isfile(final):
        kb = os.path.getsize(final)//1024
        print(f"\n🎉 合成成功: {final}  ({kb}KB)")
    else:
        # 部分编码器不支持 -c copy 时降级重编码
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
               "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p", final]
        r2 = subprocess.run(cmd, capture_output=True, text=True)
        if r2.returncode == 0 and os.path.isfile(final):
            print(f"\n🎉 合成成功(重编码): {final} ({(os.path.getsize(final)//1024)}KB)")
        else:
            print("合成失败，最后错误:")
            print(r2.stderr[-600:])

if __name__ == "__main__":
    main()
