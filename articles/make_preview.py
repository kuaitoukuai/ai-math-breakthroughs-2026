# -*- coding: utf-8 -*-
"""make_preview.py — 把公众号文章草稿 md 转成图文预览 HTML（微信阅读宽度 720px）。"""
import io, os, re, html as H

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SRC = os.path.join(ROOT, "公众号文章草稿_大大的小数据_2026-12-21.md")
OUT = os.path.join(BASE, "公众号文章预览_大大的小数据.html")


def inline(s):
    s = H.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def is_block_start(line):
    return bool(
        re.match(r"^(#{1,3} |---\s*$|> |!\[|\|)", line) or re.match(r"^(- |\d+\. )", line)
    )


def convert(md):
    lines = md.splitlines()
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        # headings
        m = re.match(r"^(#{1,3}) (.+)$", line)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if line.strip() == "---":
            out.append("<hr>")
            i += 1
            continue
        # image
        m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", line)
        if m:
            alt, src = m.group(1), m.group(2)
            img = f'<figure><img src="{H.escape(src)}" alt="{H.escape(alt)}">'
            # 下一行若是 *图 ...* 作为图注
            if i + 1 < n and re.match(r"^\*图", lines[i + 1].strip()):
                cap = lines[i + 1].strip().strip("*")
                img += f"<figcaption>{inline(cap)}</figcaption>"
                i += 1
            img += "</figure>"
            out.append(img)
            i += 1
            continue
        # blockquote
        if line.startswith("> "):
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(inline(lines[i].lstrip(">").strip()))
                i += 1
            out.append("<blockquote><p>" + "<br>".join(buf) + "</p></blockquote>")
            continue
        # table
        if line.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells)
                i += 1
            if len(rows) >= 2 and re.match(r"^:?-{2,}:?$", rows[1][0].replace(" ", "")):
                head, body = rows[0], rows[2:]
            else:
                head, body = rows[0], rows[1:]
            t = ["<div class='tw'><table><thead><tr>"]
            for c in head:
                t.append(f"<th>{inline(c)}</th>")
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        # unordered list
        if re.match(r"^- ", line):
            items = []
            while i < n and re.match(r"^- ", lines[i]):
                items.append(f"<li>{inline(lines[i][2:].strip())}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        # ordered list
        if re.match(r"^\d+\. ", line):
            items = []
            while i < n and re.match(r"^\d+\. ", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\d+\. ', '', lines[i]).strip())}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        # italic caption line
        if re.match(r"^\*图.+?\*$", line.strip()):
            out.append(f"<p class='cap'>{inline(line.strip().strip('*'))}</p>")
            i += 1
            continue
        # paragraph (join until blank / block start)
        buf = [inline(line.strip())]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(lines[i]):
            buf.append(inline(lines[i].strip()))
            i += 1
        out.append("<p>" + " ".join(buf) + "</p>")
    return "\n".join(out)


CSS = """
*{box-sizing:border-box}
body{margin:0;background:#eef0f3;color:#1a1d24;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;line-height:1.85;font-size:16px}
.page{max-width:720px;margin:0 auto;background:#fff;padding:38px 34px 56px;min-height:100vh;box-shadow:0 0 30px rgba(0,0,0,.06)}
h1{font-size:26px;line-height:1.35;letter-spacing:-.3px;margin:0 0 14px}
h2{font-size:21px;margin:38px 0 12px;padding-left:12px;border-left:4px solid #2563eb}
h3{font-size:18.5px;margin:30px 0 10px}
p{margin:12px 0;color:#1f2937}
strong{color:#111827}
hr{border:0;border-top:1px dashed #d1d5db;margin:30px 0}
blockquote{margin:16px 0;background:#f8fafc;border-left:4px solid #cbd5e1;border-radius:6px;padding:10px 16px;color:#475569}
blockquote p{margin:0;color:#475569;font-size:14.5px}
figure{margin:20px 0 8px;text-align:center}
figure img{max-width:100%;border-radius:10px;border:1px solid #e5e7eb;display:block;margin:0 auto}
figcaption,.cap{font-size:13px;color:#6b7280;text-align:center;margin:8px 0 18px}
ul,ol{margin:10px 0 14px;padding-left:24px}
li{margin:6px 0}
code{background:#f3f4f6;border-radius:4px;padding:1px 5px;font-size:13.5px}
a{color:#2563eb;text-decoration:none;word-break:break-all}
.tw{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff}
th,td{border:1px solid #e5e7eb;padding:8px 9px;text-align:left;vertical-align:top;line-height:1.55}
th{background:#f3f6fb;font-weight:700;white-space:nowrap}
"""


def main():
    with io.open(SRC, encoding="utf-8") as f:
        md = f.read()
    body = convert(md).replace('src="articles/figures/', 'src="figures/')
    doc = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>大大的小数据 · 用人类最难的数学题给 AI 公司打一次分（图文预览）</title>
<style>{CSS}</style></head><body><div class="page">{body}</div></body></html>"""
    with io.open(OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote", OUT, len(doc), "bytes")


if __name__ == "__main__":
    main()
