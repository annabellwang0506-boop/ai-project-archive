#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_dataset.py — 把"素材/成稿"两个文件夹的成对文本，转成 Alpaca 微调格式 JSON。

用法:
    python make_dataset.py --material 素材 --output 成稿 --save-to train_news.json

要求:
    素材/001.txt  与  成稿/001.txt  文件名一一对应（扩展名可混用 .txt / .md）。
    每条输出格式:
        {"instruction": ..., "input": <素材内容>, "output": <成品稿>}

可选参数:
    --instruction "自定义指令文字"   覆盖默认指令
    --task "消息改写"               在文件名含此关键词时使用对应指令（见 TASKS 字典）
"""

import argparse
import json
import sys
from pathlib import Path

# 按任务类型定制指令：文件名里包含关键词时自动套用对应指令
# 例如 素材/titles-014.txt 配 成稿/titles-014.txt 会被识别为"起标题"任务
TASKS = {
    "标题": "你是新闻标题编辑。根据下面的素材，拟3个不同风格的标题，要求准确、有信息量、不超过25字。",
    "导语": "你是新闻写作助手。根据下面的素材，写一段导语，要求不超过80字，包含核心事实（何人何事何时何地）。",
    "评论": "你是新闻评论员。根据下面的素材，写一篇300字左右的短评，观点鲜明、论证有层次。",
    "微博": "你是新媒体编辑。根据下面的素材，写一条适合微博发布的文案，控制在140字以内，可加话题标签。",
    "default": "你是新闻改写助手。根据下面的原始素材，写一则简洁、准确的新闻消息，导语不超过50字。",
}

TEXT_EXTS = {".txt", ".md"}


def read_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="ignore").strip()
    return text


def pick_instruction(stem: str, fallback: str | None) -> str:
    for key, instr in TASKS.items():
        if key in stem:
            return instr
    return fallback or TASKS["default"]


def main() -> None:
    ap = argparse.ArgumentParser(description="素材/成稿 成对文件夹 → Alpaca JSON")
    ap.add_argument("--material", required=True, help="素材文件夹")
    ap.add_argument("--output", required=True, help="成稿文件夹")
    ap.add_argument("--save-to", default="train_news.json", help="输出 JSON 文件名")
    ap.add_argument("--instruction", default=None, help="统一使用的指令（不填则按默认/任务关键词）")
    args = ap.parse_args()

    mat_dir, out_dir = Path(args.material), Path(args.output)
    if not mat_dir.is_dir() or not out_dir.is_dir():
        sys.exit(f"错误：找不到文件夹 {mat_dir} 或 {out_dir}，请确认路径。")

    def stems(d: Path) -> dict[str, Path]:
        return {p.stem: p for p in d.iterdir() if p.suffix.lower() in TEXT_EXTS}

    mats, outs = stems(mat_dir), stems(out_dir)
    pairs = sorted(set(mats) & set(outs))
    if not pairs:
        sys.exit("错误：两个文件夹里没有同名的成对文件（如 素材/001.txt 和 成稿/001.txt）。")

    missing = sorted(set(mats) ^ set(outs))
    records, skipped = [], 0
    for stem in pairs:
        mat_text, out_text = read_text(mats[stem]), read_text(outs[stem])
        if not mat_text or not out_text:
            skipped += 1
            print(f"  [跳过] {stem}: 素材或成稿为空")
            continue
        records.append({
            "instruction": pick_instruction(stem, args.instruction),
            "input": mat_text,
            "output": out_text,
        })

    out_path = Path(args.save_to)
    out_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"\n完成：写出 {len(records)} 条 → {out_path.resolve()}")
    if skipped:
        print(f"跳过 {skipped} 条空白文件")
    if missing:
        print(f"以下文件没有配对成功，请检查文件名：{', '.join(missing)}")
    if len(records) < 300:
        print("提示：当前不足 300 条，建议继续扩充数据后再训练。")


if __name__ == "__main__":
    main()
