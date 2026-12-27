# -*- coding: utf-8 -*-
"""从「人民日报评论」RSS 中按栏目白名单筛出精简版（零冗余、供职测每日阅读）。

用法:
  python rmrb_focus.py -i rmrb_comment.xml -o rmrb_focus.xml
  python rmrb_focus.py -i rmrb_comment.xml -o rmrb_focus.xml --cols "人民时评,评论员观察,人民论坛,今日谈"

说明: 直接按原文 <item> 块过滤，完整保留 CDATA 全文，不重新转义。
"""
import re, sys, html, argparse, os

DEFAULT_COLS = ("人民时评", "评论员观察", "人民论坛")


def column_of(title):
    m = re.search(r"（([^）]+)）\s*$", title)
    return m.group(1) if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--in", dest="inp", default="rmrb_comment.xml")
    ap.add_argument("-o", "--out", default="rmrb_focus.xml")
    ap.add_argument("--cols", default=",".join(DEFAULT_COLS),
                    help="保留的栏目名，逗号分隔")
    ap.add_argument("--prefix", default="", help="额外保留的标题前缀，逗号分隔")
    args = ap.parse_args()

    cols = {c.strip() for c in args.cols.split(",") if c.strip()}
    prefixes = tuple(p.strip() for p in args.prefix.split(",") if p.strip())

    raw = open(args.inp, encoding="utf-8").read()
    pos = raw.find("<item>")
    if pos < 0:
        print("输入 XML 无 <item>，跳过")
        sys.exit(1)
    head = raw[:pos]
    blocks = re.findall(r"<item>.*?</item>", raw, re.S)
    kept, stat = [], {}
    for b in blocks:
        m = re.search(r"<title>(.*?)</title>", b, re.S)
        title = html.unescape(m.group(1)).strip() if m else ""
        col = column_of(title)
        ok = col in cols or (prefixes and title.startswith(prefixes))
        stat[col or "(无栏目)"] = stat.get(col or "(无栏目)", 0) + (1 if ok else 0)
        if ok:
            kept.append(b)

    out = head + "\n".join(kept) + "\n</channel></rss>\n"
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(out)
    print("%s -> %s | 保留 %d/%d 篇 | 栏目: %s" % (
        os.path.basename(args.inp), os.path.basename(args.out),
        len(kept), len(blocks),
        ", ".join("%s:%d" % (k, v) for k, v in sorted(stat.items()) if v)))


if __name__ == "__main__":
    main()
