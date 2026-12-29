#!/usr/bin/env python3
"""查詢與修正 Mac 內建注音的學習詞庫。只印出點名的詞。"""
import argparse, os, shutil, sqlite3, subprocess, sys, time
from datetime import datetime

HOME = os.path.expanduser("~")
LIVE = HOME + "/Library/Dictionaries/DynamicPhraseLexicon_zh_Hant_zhuyin.db"
BACKUP = HOME + "/Library/Application Support/zhuyin-backup"


def connect(path, write=False):
    if not os.path.exists(path):
        sys.exit("找不到詞庫：" + path)
    if write:
        return sqlite3.connect(path, timeout=5)
    return sqlite3.connect("file:%s?mode=ro" % path.replace("?", "%3f").replace("#", "%23"), uri=True)


def healthy(path):
    c = connect(path)
    try:
        ok = c.execute("pragma integrity_check").fetchone()[0] == "ok"
        c.execute("select Surface, Reading from Words limit 1").fetchall()
        return ok
    except sqlite3.DatabaseError:
        return False
    finally:
        c.close()


def rows(c):
    return [(i, bytes(s).decode("utf-16-le", "replace")) for i, s in c.execute("select rowid, Surface from Words")]


def report(path, words):
    c = connect(path)
    r = rows(c)
    c.close()
    print("詞庫共 %d 筆" % len(r))
    for w in words:
        print("  %s：%d 筆" % (w, sum(w in s for _, s in r)))


def stop(live, sig):
    if live:
        subprocess.run(["pkill", sig, "-u", str(os.getuid()), "-x", "TCIM_Extension"])
        time.sleep(4 if sig == "-TERM" else 1)


def backup(path):
    os.makedirs(BACKUP, mode=0o700, exist_ok=True)
    dst = os.path.join(BACKUP, datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".db")
    shutil.copy2(path, dst)
    os.chmod(dst, 0o600)
    if not healthy(dst):
        sys.exit("備份檢查沒過，沒有改任何東西")
    print("已備份：" + dst)


def replace(text, pairs, keep):
    """換掉錯的詞，但跳過 keep 裡的正常詞。"""
    out, i = "", 0
    while i < len(text):
        k = next((k for k in keep if text.startswith(k, i)), None)
        if k:
            out += k
            i += len(k)
            continue
        p = next(((a, b) for a, b in pairs if text.startswith(a, i)), None)
        if p:
            out += p[1]
            i += len(p[0])
        else:
            out += text[i]
            i += 1
    return out


def plan(path, pairs, keep):
    c = connect(path)
    ch = [(i, s, replace(s, pairs, keep)) for i, s in rows(c)]
    c.close()
    return [x for x in ch if x[1] != x[2]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=LIVE, help="測試用：指定詞庫副本，不會重啟注音")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("words", nargs="+")
    p = sub.add_parser("fix"); p.add_argument("pairs", nargs="+", metavar="錯=對")
    p.add_argument("--keep", default="", help="不要動的正常詞，用逗號分開")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--max", type=int, default=30, help="超過這個筆數就不改")
    p = sub.add_parser("restore"); p.add_argument("file")
    a = ap.parse_args()
    live = os.path.realpath(a.db) == os.path.realpath(LIVE)

    if a.cmd == "check":
        return report(a.db, a.words)

    if a.cmd == "restore":
        if not os.path.exists(a.file) or not healthy(a.file):
            sys.exit("備份檔不存在或有問題，沒有還原")
        stop(live, "-TERM")
        backup(a.db)
        shutil.copy2(a.file, a.db)
        stop(live, "-KILL")
        print("已還原" if healthy(a.db) else "還原後檢查沒過，請用上面的備份再還原一次")
        return

    pairs = []
    for x in a.pairs:
        w = x.split("=")
        if len(w) != 2 or not all(w) or w[0] == w[1] or len(w[0]) != len(w[1]):
            sys.exit("格式要是 錯=對，而且字數相同：" + x)
        pairs.append(tuple(w))
    keep = [k for k in a.keep.split(",") if k]
    words = [w for p in pairs for w in p]

    if not a.dry_run:
        stop(live, "-TERM")  # 讓注音先把剛學的存進檔案
    changes = plan(a.db, pairs, keep)
    for _, s, n in changes:
        print("  %s → %s" % (s, n))
    print("%s %d 筆" % ("會改" if a.dry_run else "要改", len(changes)))
    if a.dry_run or not changes:
        return
    if len(changes) > a.max:
        sys.exit("超過 %d 筆，沒有改。確認後再加 --max" % a.max)
    backup(a.db)
    c = connect(a.db, write=True)
    with c:
        c.executemany("update Words set Surface=? where rowid=?", [(n.encode("utf-16-le"), i) for i, _, n in changes])
    c.close()
    stop(live, "-KILL")  # 不讓它把記憶體裡的舊資料寫回來
    if live:
        time.sleep(4)
    print("詞庫檢查：" + ("正常" if healthy(a.db) else "有問題，請還原備份"))
    report(a.db, words)


if __name__ == "__main__":
    main()
