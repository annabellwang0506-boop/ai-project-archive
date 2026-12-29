#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
口播工坊卡密管理工具
  python3 manage.py init            初始化数据库
  python3 manage.py gen --n 10 --uses 1   生成 10 个单次卡密（打印可直接发货）
  python3 manage.py gen --n 2 --uses 5    生成 2 个 5 次卡密（对应“5条装”SKU）
  python3 manage.py list            查看全部卡密
"""
import argparse
import secrets
import sqlite3
import string
import sys
import time
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # 去掉易混淆的 I L O 0 1


def ensure(con):
    con.execute("""CREATE TABLE IF NOT EXISTS codes(
        code TEXT PRIMARY KEY, uses_left INTEGER NOT NULL DEFAULT 1,
        created REAL NOT NULL)""")
    con.commit()


def gen_code(prefix="KB"):
    seg = "".join(secrets.choice(ALPHABET) for _ in range(4))
    return f"{prefix}-{seg}-{seg}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["init", "gen", "list"])
    p.add_argument("--n", type=int, default=1)
    p.add_argument("--uses", type=int, default=1)
    p.add_argument("--prefix", default="KB")
    a = p.parse_args()

    con = sqlite3.connect(DB_PATH)
    ensure(con)

    if a.cmd == "init":
        print("数据库已初始化:", DB_PATH)
    elif a.cmd == "gen":
        made = []
        for _ in range(a.n):
            code = gen_code(a.prefix)
            con.execute("INSERT OR REPLACE INTO codes(code,uses_left,created) VALUES(?,?,?)",
                        (code, a.uses, time.time()))
            made.append(code)
        con.commit()
        print(f"已生成 {a.n} 个卡密（每个可用 {a.uses} 次），直接复制发货：\n")
        for c in made:
            print(" ", c)
    elif a.cmd == "list":
        rows = con.execute("SELECT code,uses_left,created FROM codes ORDER BY created DESC").fetchall()
        print(f"共 {len(rows)} 个卡密：\n卡密            剩余次数  创建时间")
        for code, uses, ts in rows:
            print(f"{code:<16} {uses:>4}     {time.strftime('%m-%d %H:%M', time.localtime(ts))}")
    con.close()


if __name__ == "__main__":
    sys.exit(main())
