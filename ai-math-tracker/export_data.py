# -*- coding: utf-8 -*-
"""
export_data.py — 把三份数据导出为 JSON + CSV 到仓库 data/ 目录（供 GitHub 开源与复现）。
数据源：
  .sheet-materials/20261221_111500/data.json   顶级数学宣称事件 46 条
  .sheet-materials/20261221_120000/data.json   未解数学问题分级 62 条
  AIHOT数学经济新闻搜索清单_2026-12-21.md      消息来源 20 条（数学 8 + 经济 12）
  .未解数学问题分级库_2026-12-21.ref/spec.mjs  来源代码表
用法：python export_data.py
"""
import io, os, re, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA_DIR = os.path.join(ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def load_json(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def write_json(name, obj):
    p = os.path.join(DATA_DIR, name)
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print("wrote", p, len(obj) if isinstance(obj, list) else "")


def write_csv(name, rows, cols):
    p = os.path.join(DATA_DIR, name)
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    print("wrote", p, len(rows))


claims = load_json(".sheet-materials/20261221_111500/data.json")
unsolved = load_json(".sheet-materials/20261221_120000/data.json")

# 来源代码表
spec_txt = io.open(os.path.join(ROOT, ".未解数学问题分级库_2026-12-21.ref", "spec.mjs"), encoding="utf-8").read()
m = re.search(r"const SRC = \{(.*?)\n\};", spec_txt, re.S)
src_legend = []
for line in m.group(1).splitlines():
    mm = re.search(r'"([A-Z0-9]+)":"([^"]+)"', line)
    if mm:
        code, val = mm.groups()
        name, url = val.split("|", 1)
        src_legend.append({"code": code, "name": name, "url": url})

# 新闻
md_txt = io.open(os.path.join(ROOT, "AIHOT数学经济新闻搜索清单_2026-12-21.md"), encoding="utf-8").read()
parsed_txt = io.open(os.path.join(ROOT, ".aihot-search", "parsed.txt"), encoding="utf-8").read()
meta_by_page = {}
for b in parsed_txt.split("---"):
    t = re.search(r"^T: (.+)$", b, re.M)
    d = re.search(r"^D: (\S+ \S+) \| S:\s*(.*?)\s*\| C:\s*(.*?)\s*\| KW:", b, re.M)
    p = re.search(r"^PAGE: (https://\S+)", b, re.M)
    o = re.search(r"^ORIG: (\S*)", b, re.M)
    if t and p:
        meta_by_page[p.group(1)] = {
            "title": t.group(1).strip(),
            "datetime": d.group(1) if d else "",
            "source": d.group(2).strip() if d else "",
            "cat": d.group(3).strip() if d else "",
            "orig": o.group(1).strip() if o else "",
        }

row_re = re.compile(
    r"^\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(https://aihot\.news/items/[a-z0-9]+)\s*\|\s*(https?://[^|\s]+)\s*\|",
    re.M,
)


def parse_news(section, cat):
    out = []
    for mm in row_re.finditer(section):
        date, subject, summary, page, orig = mm.groups()
        meta = meta_by_page.get(page, {})
        out.append({
            "cat": cat,
            "date": date.strip(),
            "subject": "" if subject.strip() in ("—", "-") else subject.strip(),
            "summary": summary.replace("**", "").strip(),
            "title": meta.get("title") or summary.replace("**", "").strip(),
            "source": meta.get("source", ""),
            "page": page,
            "orig": orig.strip(),
        })
    return out


math_sec = md_txt.split("### 数学类新闻")[1].split("### 经济/金融类新闻")[0]
econ_sec = md_txt.split("### 经济/金融类新闻")[1].split("### 噪声条目")[0]
news = parse_news(math_sec, "数学") + parse_news(econ_sec, "经济")
assert len(news) == 20, len(news)

write_json("top-claims-46.json", claims)
write_csv("top-claims-46.csv", claims, list(claims[0].keys()))
write_json("unsolved-problems-62.json", unsolved)
write_csv("unsolved-problems-62.csv", unsolved, list(unsolved[0].keys()))
write_json("news-sources-20.json", news)
write_csv("news-sources-20.csv", news, ["cat", "date", "subject", "title", "source", "summary", "page", "orig"])
write_json("source-codes.json", src_legend)
print("done")
