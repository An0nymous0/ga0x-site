#!/usr/bin/env python3
"""
构建后生成 .md 出口 —— AI 可直接抓取的 Markdown 原文。

为什么不用 Astro endpoint 做 .md：
  `[path].md.ts` 双扩展名会被 markdown 插件/Vite 的 TS 转换干扰，
  rest 参数与 .md 后缀组合在 7.4.x 上不稳定（实测 Missing parameter / Unexpected token）。
  构建后脚本是确定性的，且能保证 .md 与 HTML 一一对应。

用法：npm run build 会自动调用（见 package.json postbuild）
"""
import os, re, shutil, sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_CONTENT = os.path.join(W, "src/content")
DIST = os.path.join(W, "dist")

def parse_fm(txt):
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', txt, re.S)
    if not m:
        return {}, txt
    fm = {}
    for line in m.group(1).splitlines():
        mm = re.match(r'^([\w-]+):\s*(.*)$', line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip()
    return fm, m.group(2)

def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    return v

written = {"blog": 0, "docs": 0}

for kind in ("blog", "docs"):
    base = os.path.join(SRC_CONTENT, kind)
    if not os.path.isdir(base):
        continue
    for dp, _, fns in os.walk(base):
        for fn in fns:
            if not fn.endswith((".md", ".mdx")) or not fn.startswith("index."):
                continue
            p = os.path.join(dp, fn)
            txt = open(p, encoding="utf-8").read()
            fm, body = parse_fm(txt)
            url_path = unquote(fm.get("url_path", ""))
            title = unquote(fm.get("title", ""))
            if not url_path:
                print(f"  ! 跳过（无 url_path）: {p}")
                continue

            # 目录结构：dist/blog/<url_path>.md
            out_dir = os.path.join(DIST, kind, os.path.dirname(url_path))
            os.makedirs(out_dir, exist_ok=True)
            out = os.path.join(DIST, kind, url_path + ".md")

            header = ["---", f"title: {title}"]
            for k in ("date", "tags"):
                if k in fm:
                    header.append(f"{k}: {fm[k]}")
            header += ["---", ""]
            open(out, "w", encoding="utf-8").write("\n".join(header) + body)
            written[kind] += 1

print(f"[postbuild] .md 出口: blog={written['blog']} docs={written['docs']}")

# 校验：每个 .md 都有对应 .html
missing = []
for kind in ("blog", "docs"):
    d = os.path.join(DIST, kind)
    for dp, _, fns in os.walk(d):
        for fn in fns:
            if fn.endswith(".md"):
                html = os.path.join(dp, fn[:-3] + ".html")
                if not os.path.exists(html):
                    missing.append(os.path.relpath(html, DIST))
if missing:
    print(f"[postbuild] ⚠ {len(missing)} 个 .md 没有对应 .html:")
    for m in missing[:10]:
        print("   " + m)
else:
    print("[postbuild] ✓ 所有 .md 都有对应 .html")
