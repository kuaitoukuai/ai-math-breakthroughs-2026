# -*- coding: utf-8 -*-
"""把 openai-722-special.html 合并进 index.html，作为第 4 个标签页。
专题 CSS 加 #special 作用域前缀，避免与看板样式冲突。"""
import re, io

BASE = r'C:/Users/admin/WorkBuddy/2026-12-20-01-02-16/ai-math-tracker/frontend'
with io.open(BASE + '/index.html', encoding='utf-8') as f:
    idx = f.read()
with io.open(BASE + '/openai-722-special.html', encoding='utf-8') as f:
    sp = f.read()

# 1) 提取专题 <style> 与 <body>
sp_css = re.search(r'<style>(.*?)</style>', sp, re.S).group(1)
sp_body = re.search(r'<body>(.*?)</body>', sp, re.S).group(1).strip()

# 2) 专题 CSS 加 #special 作用域：:root -> #special；选择器前缀化
def prefix_css(css):
    css = css.replace(':root{', '#special{')
    # 先剥离所有 CSS 注释，避免注入到选择器中间
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    # 去掉 body/html 全局规则（追踪台已有），保留 @media 内的选择器但加前缀
    css = re.sub(r'(?m)^\s*body\{[^}]*\}\s*\n', '', css)
    css = re.sub(r'(?m)^\s*html\{[^}]*\}\s*\n', '', css)
    out = []
    i = 0
    n = len(css)
    buf = ''
    while i < n:
        ch = css[i]
        if ch == '{':
            sel = buf.strip()
            depth = 1
            j = i + 1
            while j < n and depth:
                if css[j] == '{': depth += 1
                elif css[j] == '}': depth -= 1
                j += 1
            block = css[i+1:j-1]
            if sel.startswith('@media'):
                out.append(sel + '{' + prefix_css(block) + '}')
            elif sel.startswith('#special'):
                out.append(sel + '{' + block + '}')
            else:
                parts = [s.strip() for s in sel.split(',')]
                newsel = ', '.join('#special ' + p for p in parts)
                out.append(newsel + '{' + block + '}')
            i = j
            buf = ''
        else:
            buf += ch
            i += 1
    return ''.join(out) + buf

sp_css_scoped = prefix_css(sp_css)

# 3) 专题 body 内面包屑/页脚链接改为站内 tab 跳转（用 data-goto 属性）
sp_body = sp_body.replace(
    '<a href="https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h">AI 数学进展追踪台</a>',
    '<a href="#" data-goto="dash">AI 数学进展追踪台</a>')
sp_body = sp_body.replace(
    '<a href="https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h">← 返回追踪台看板</a>',
    '<a href="#" data-goto="dash">← 返回追踪台看板</a>')

# 4) 组装进 index.html
# 4a) tabs 加按钮
merged = idx.replace(
    '    <button class="tab" data-tab="entry">录入新进展</button>\n  </div>',
    '    <button class="tab" data-tab="entry">录入新进展</button>\n'
    '    <button class="tab" data-tab="special">722 专题</button>\n  </div>')

# 4b) 新增 panel（放在录入 panel 之后、wrap 结束前）
panel = ('\n  <!-- 722 专题 -->\n'
         '  <section class="panel" id="special">\n' + sp_body + '\n  </section>\n')
marker = '  </section>\n</div>\n\n<script>'
assert marker in merged, 'panel insert marker not found'
merged = merged.replace(marker, '  </section>\n' + panel + '</div>\n\n<script>', 1)

# 4c) CSS 追加到主 style 末尾
merged = merged.replace('  @media(max-width:700px){h1{font-size:20px}.kpi .num{font-size:25px}th,td{padding:8px 6px;font-size:12px}}\n</style>',
                        '  @media(max-width:700px){h1{font-size:20px}.kpi .num{font-size:25px}th,td{padding:8px 6px;font-size:12px}}\n'
                        '  /* ===== OpenAI 722 专题（作用域隔离） ===== */\n' + sp_css_scoped + '\n</style>')

# 4d) tab 切换时支持 data-goto 返回看板 + 切到专题时滚顶
old_click = """        t.classList.add('active');
        byId(t.getAttribute('data-tab')).classList.add('active');
        if(t.getAttribute('data-tab')==='dash') renderCharts();"""
new_click = """        t.classList.add('active');
        byId(t.getAttribute('data-tab')).classList.add('active');
        window.scrollTo(0,0);
        if(t.getAttribute('data-tab')==='dash') renderCharts();"""
assert old_click in merged, 'tab click marker not found'
merged = merged.replace(old_click, new_click)

# data-goto 绑定（放在 boot 内的 tab 绑定之后）
old_bind = """    });
    if(!db){"""
new_bind = """    });
    document.querySelectorAll('[data-goto]').forEach(function(a){
      a.addEventListener('click',function(ev){
        ev.preventDefault();
        var target=a.getAttribute('data-goto');
        var t=document.querySelector('.tab[data-tab="'+target+'"]');
        if(t)t.click();
      });
    });
    if(!db){"""
assert old_bind in merged, 'data-goto bind marker not found'
merged = merged.replace(old_bind, new_bind, 1)

with io.open(BASE + '/index_merged.html', 'w', encoding='utf-8') as f:
    f.write(merged)

print('OK merged bytes:', len(merged))
print('tabs:', merged.count('data-tab='))
print('#special scoped rules:', sp_css_scoped.count('#special'))
