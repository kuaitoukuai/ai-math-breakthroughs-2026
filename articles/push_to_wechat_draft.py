# -*- coding: utf-8 -*-
"""
push_to_wechat_draft.py — 把公众号草稿 md 的「正文」推送进微信公众号草稿箱（大大的小数据）。
流程：
  1. 解析 md 正文（### 一、 … 到 ## 数据附表 之前）
  2. 5 张正文图 → media/uploadimg 拿 mmbiz URL
  3. 封面 01_cover.png → material/add_material 拿 thumb_media_id
  4. 组装内联样式 HTML（≤19500 字符安全线）→ draft/add 写草稿箱
用法：
  python articles/push_to_wechat_draft.py --dry-run    # 只统计长度/写预览，不联网
  python articles/push_to_wechat_draft.py             # 正式写入草稿箱
凭据：从历史项目 test_draft.py 按正则读取（不回显）
"""
import io, os, re, sys, json, html, mimetypes, urllib.request, urllib.parse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE_DIR)
MD = os.path.join(ROOT, "公众号文章草稿_大大的小数据_2026-12-21.md")
CRED_FILE = r"C:\Users\admin\Desktop\个人文件夹7月份\个人文件夹7月份\京东联盟2026.7.20\微信公众号api生成文章2026.8.11\test_draft.py"

TITLE = "哪个 AI 更聪明？现在能给它打分的，只剩人类最难的几道数学题"
DIGEST = "AI 公司都在宣称证明千禧年难题。我们用 23 个顶级数学结果做了张计分卡：最猛的不一定最可信。"
AUTHOR = "大大的小数据"
SOURCE_URL = "https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h"

API = "https://api.weixin.qq.com"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

# ---------- 内联样式（公众号正文） ----------
S_P = "margin:0 0 18px;font-size:16px;line-height:1.85;color:#3d3d3d;letter-spacing:0.3px;"
S_H2 = ("margin:38px 0 16px;padding:6px 0 6px 12px;font-size:19px;font-weight:bold;"
        "color:#0f172a;border-left:5px solid #2563eb;line-height:1.5;")
S_QUOTE = ("margin:22px 0 18px;padding:14px 18px;background:#f8fafc;border-left:4px solid #94a3b8;"
           "color:#475569;font-size:15px;line-height:1.8;border-radius:0 6px 6px 0;")
S_UL = "margin:0 0 18px;padding-left:22px;"
S_LI = "margin-bottom:10px;font-size:16px;line-height:1.8;color:#3d3d3d;"
S_IMG = "width:100%;display:block;margin:20px auto 0;border-radius:6px;"
S_CAP = "text-align:center;font-size:13px;color:#94a3b8;margin:2px 0 22px;line-height:1.7;"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return t


def parse_body(md):
    """返回 (html_template, images) — images 是正文里出现的图片相对路径列表（按出现顺序）"""
    lines = md.split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("### 一、"))
    end = next(i for i, l in enumerate(lines) if l.startswith("## 数据附表"))
    seg = lines[start:end]
    while seg and seg[-1].strip() in ("", "---"):
        seg.pop()

    out, images = [], []
    i = 0
    while i < len(seg):
        s = seg[i].strip()
        if not s:
            i += 1
            continue
        # 图片
        m = re.match(r"^!\[.*?\]\((.+?)\)\s*$", s)
        if m:
            path = m.group(1).strip()
            images.append(path)
            out.append('<img src="{{IMG:%d}}" style="%s">' % (len(images) - 1, S_IMG))
            # 找图注：跳过空行，若下一非空行是 *图 ...*
            j = i + 1
            while j < len(seg) and not seg[j].strip():
                j += 1
            if j < len(seg) and re.match(r"^\*图.+?\*$", seg[j].strip()):
                cap = seg[j].strip().strip("*")
                out.append('<p style="%s">%s</p>' % (S_CAP, inline(cap)))
                i = j + 1
            else:
                i += 1
            continue
        # 引用块
        if s.startswith(">"):
            buf = []
            while i < len(seg) and seg[i].strip().startswith(">"):
                buf.append(seg[i].strip().lstrip(">").strip())
                i += 1
            out.append('<blockquote style="%s">%s</blockquote>' % (S_QUOTE, inline(" ".join(buf))))
            continue
        # 小标题
        if s.startswith("### "):
            out.append('<h2 style="%s">%s</h2>' % (S_H2, inline(s[4:])))
            i += 1
            continue
        # 无序列表
        if re.match(r"^[-*]\s+", s):
            items = []
            while i < len(seg) and re.match(r"^[-*]\s+", seg[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", seg[i].strip()))
                i += 1
            out.append('<ul style="%s">%s</ul>' % (
                S_UL, "".join('<li style="%s">%s</li>' % (S_LI, inline(x)) for x in items)))
            continue
        # 有序列表
        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < len(seg) and re.match(r"^\d+\.\s+", seg[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", seg[i].strip()))
                i += 1
            out.append('<ol style="%s">%s</ol>' % (
                S_UL, "".join('<li style="%s">%s</li>' % (S_LI, inline(x)) for x in items)))
            continue
        # 段落
        buf = [s]
        i += 1
        while i < len(seg) and seg[i].strip() and not re.match(
                r"^(#|>|\||!\[|[-*]\s|\d+\.\s|-{3,})", seg[i].strip()):
            buf.append(seg[i].strip())
            i += 1
        out.append('<p style="%s">%s</p>' % (S_P, inline(" ".join(buf))))
    return "".join(out), images


# ---------- 网络 ----------
def load_credentials():
    s = io.open(CRED_FILE, encoding="utf-8").read()
    appid = re.search(r'APP_ID\s*=\s*os\.environ\.get\([^,]+,\s*"([^"]+)"\)', s).group(1)
    secret = re.search(r'APP_SECRET\s*=\s*os\.environ\.get\([^,]+,\s*"([^"]+)"\)', s).group(1)
    return appid, secret


def post_json(path, token, payload):
    req = urllib.request.Request(
        "%s%s?access_token=%s" % (API, path, token),
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    return json.loads(OPENER.open(req, timeout=60).read().decode("utf-8"))


def post_file(path, token, filepath, extra_query=""):
    boundary = "----wb%s" % os.urandom(8).hex()
    fn = os.path.basename(filepath)
    ctype = mimetypes.guess_type(fn)[0] or "application/octet-stream"
    b = io.BytesIO()
    b.write(("--%s\r\n" % boundary).encode())
    b.write(('Content-Disposition: form-data; name="media"; filename="%s"\r\n' % fn).encode("utf-8"))
    b.write(("Content-Type: %s\r\n\r\n" % ctype).encode())
    b.write(open(filepath, "rb").read())
    b.write(("\r\n--%s--\r\n" % boundary).encode())
    req = urllib.request.Request(
        "%s%s?access_token=%s%s" % (API, path, token, extra_query),
        data=b.getvalue(),
        headers={"Content-Type": "multipart/form-data; boundary=%s" % boundary},
        method="POST")
    return json.loads(OPENER.open(req, timeout=120).read().decode("utf-8"))


def main():
    dry = "--dry-run" in sys.argv
    md = io.open(MD, encoding="utf-8").read()
    tpl, images = parse_body(md)
    print("标题:", TITLE)
    print("摘要:", DIGEST)
    print("正文图片:", len(images), [os.path.basename(x) for x in images])
    print("模板长度(含占位符):", len(tpl))

    if dry:
        dummy = tpl
        for idx, p in enumerate(images):
            dummy = dummy.replace("{{IMG:%d}}" % idx, os.path.relpath(os.path.join(ROOT, p), BASE_DIR).replace("\\", "/"))
        io.open(os.path.join(BASE_DIR, "_wechat_preview.html"), "w", encoding="utf-8").write(
            '<meta charset="utf-8"><div style="max-width:677px;margin:0 auto;padding:16px;'
            'font-family:-apple-system,\'PingFang SC\',sans-serif;background:#fff;">' + dummy + "</div>")
        print("[dry-run] 预览: articles/_wechat_preview.html")
        return

    appid, secret = load_credentials()
    tk = json.loads(OPENER.open(
        "%s/cgi-bin/token?grant_type=client_credential&appid=%s&secret=%s"
        % (API, appid, urllib.parse.quote(secret)), timeout=20).read().decode("utf-8"))
    if "access_token" not in tk:
        sys.exit("获取 token 失败: %s" % json.dumps(tk, ensure_ascii=False))
    token = tk["access_token"]
    print("[1/4] token OK")
    upd = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--update=")), None)

    urls = []
    for p in images:
        fp = os.path.join(ROOT, p)
        r = post_file("/cgi-bin/media/uploadimg", token, fp)
        if not r.get("url"):
            sys.exit("图片上传失败 %s: %s" % (p, json.dumps(r, ensure_ascii=False)[:200]))
        urls.append(r["url"])
    print("[2/4] 正文图 %d 张已上传（mmbiz）" % len(urls))

    if upd:
        req = urllib.request.Request(
            "%s/cgi-bin/draft/get?access_token=%s" % (API, token),
            data=json.dumps({"media_id": upd}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        cur = json.loads(OPENER.open(req, timeout=30).read().decode("utf-8"))
        items = cur.get("news_item") or []
        thumb = items[0].get("thumb_media_id") if items else None
        if thumb:
            print("[3/4] 复用原草稿封面素材（不新增）")
        else:
            # draft/get 有时不回 thumb_media_id（实测为空），退回重新上传封面素材
            cover = os.path.join(BASE_DIR, "figures", "01_cover.png")
            up = post_file("/cgi-bin/material/add_material", token, cover, "&type=image")
            thumb = up.get("media_id")
            print("[3/4] 原草稿 thumb 不可读 → 重新上传封面素材")
        if not thumb:
            sys.exit("封面上传失败: %s" % json.dumps(cur, ensure_ascii=False)[:200])
    else:
        cover = os.path.join(BASE_DIR, "figures", "01_cover.png")
        up = post_file("/cgi-bin/material/add_material", token, cover, "&type=image")
        thumb = up.get("media_id")
        if not thumb:
            sys.exit("封面上传失败: %s" % json.dumps(up, ensure_ascii=False)[:200])
        print("[3/4] 封面已上传为永久素材")

    content = tpl
    for idx, u in enumerate(urls):
        content = content.replace("{{IMG:%d}}" % idx, u)

    SAFE = 19500
    print("    正文 HTML 长度: %d（安全线 %d，微信上限 20000）" % (len(content), SAFE))
    if len(content) > SAFE:
        sys.exit("正文超长，需压缩")

    article = {
        "title": TITLE, "author": AUTHOR, "digest": DIGEST, "content": content,
        "content_source_url": SOURCE_URL, "thumb_media_id": thumb,
        "need_open_comment": 1, "only_fans_can_comment": 0,
    }
    if upd:
        res = post_json("/cgi-bin/draft/update", token, {"media_id": upd, "index": 0, "articles": article})
        if res.get("errcode") != 0:
            sys.exit("更新草稿失败: %s" % json.dumps(res, ensure_ascii=False)[:300])
        mid = upd
        print("[4/4] 草稿已覆盖更新 OK（不新增条目）")
    else:
        res = post_json("/cgi-bin/draft/add", token, {"articles": [article]})
        if not res.get("media_id"):
            sys.exit("建草稿失败: %s" % json.dumps(res, ensure_ascii=False)[:300])
        mid = res["media_id"]
        print("[4/4] 草稿已写入草稿箱 OK")
    print(">>> media_id:", mid)

    # 回读校验（draft/get 必须 POST）
    req = urllib.request.Request(
        "%s/cgi-bin/draft/get?access_token=%s" % (API, token),
        data=json.dumps({"media_id": mid}).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    chk = json.loads(OPENER.open(req, timeout=30).read().decode("utf-8"))
    arts = chk.get("news_item") or []
    if arts:
        a = arts[0]
        c = a.get("content") or ""
        print(">>> 回读: title=%s | content_len=%d | img=%d | 含站点=%s | 含GitHub=%s | 含占位符=%s" % (
            a.get("title"), len(c), c.count("<img"),
            "workbuddy.link" in c, "github.com/kuaitoukuai" in c, "{{IMG:" in c))


if __name__ == "__main__":
    main()
