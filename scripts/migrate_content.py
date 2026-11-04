#!/usr/bin/env python3
"""
Docusaurus -> Astro 内容迁移
保留原始 URL 是硬约束：URL 变了等于丢收录。
"""
import os, re, shutil, json, sys

SRC = "/Users/xugao/Developer/my/projects/archive/ga0x-site"
DST = "/Users/xugao/Developer/my/projects/archive/ga0x-site-astro"

report = {"blog": [], "docs": [], "warnings": []}

def parse_frontmatter(txt):
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', txt, re.S)
    if not m:
        return {}, txt
    raw, body = m.group(1), m.group(2)
    # 只做简单 key: value 解析，够用
    fm = {}
    for line in raw.splitlines():
        mm = re.match(r'^([a-zA-Z_][\w-]*):\s*(.*)$', line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip()
    return fm, body

def yaml_str(v):
    v = str(v)
    if any(c in v for c in ':#{}[]&*!|>\'"%@`') or v.startswith(('-', '?', ' ')):
        return "'" + v.replace("'", "''") + "'"
    return v

# ---------- BLOG ----------
blog_dst = os.path.join(DST, "src/content/blog")
os.makedirs(blog_dst, exist_ok=True)

blog_src_dir = os.path.join(SRC, "blog")
for entry in sorted(os.listdir(blog_src_dir)):
    if entry == "authors.yml":
        continue
    src_path = os.path.join(blog_src_dir, entry)
    if not os.path.isdir(src_path):
        # 单文件形式 2020-07-28-centos7-install-nfs.md
        if not entry.endswith(('.md', '.mdx')):
            continue
        base = entry
        readme = src_path
    else:
        readme = None
        for cand in ("index.md", "index.mdx"):
            if os.path.exists(os.path.join(src_path, cand)):
                readme = os.path.join(src_path, cand)
                base = cand
                break
        if readme is None:
            report["warnings"].append(f"blog/{entry}: 无 index.md")
            continue

    txt = open(readme, encoding='utf-8').read()
    fm, body = parse_frontmatter(txt)

    # slug: Docusaurus 规则 —— 目录名去掉 YYYY-MM-DD- 前缀
    if 'slug' in fm:
        slug = fm['slug'].strip().strip('"\'')
    else:
        stem = entry if os.path.isdir(src_path) else entry.rsplit('.', 1)[0]
        slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', stem)
    slug = slug.strip('/')

    # 日期：从目录/文件名前缀取
    date = None
    m = re.match(r'^(\d{4}-\d{2}-\d{2})', entry)
    if m:
        date = m.group(1)
    else:
        report["warnings"].append(f"blog/{entry}: 无法从文件名提取日期")
        date = "2020-01-01"

    # 复制同目录静态资源（图片）
    out_dir = os.path.join(blog_dst, slug)
    os.makedirs(out_dir, exist_ok=True)
    if os.path.isdir(src_path):
        for f in os.listdir(src_path):
            if f in ("index.md", "index.mdx"):
                continue
            s = os.path.join(src_path, f)
            if os.path.isfile(s):
                shutil.copy2(s, os.path.join(out_dir, f))

    title = fm.get('title', slug).strip().strip('"\'')
    tags_raw = fm.get('tags', '[]')
    tags = re.findall(r'[^\[\],\s]+', tags_raw) if tags_raw else []

    out = ["---", f"title: {yaml_str(title)}", f"date: {date}"]
    if tags:
        out.append("tags: [" + ", ".join(yaml_str(t) for t in tags) + "]")
    out.append("---")
    content = "\n".join(out) + "\n" + body

    out_name = "index.mdx" if base.endswith('.mdx') else "index.md"
    open(os.path.join(out_dir, out_name), "w", encoding='utf-8').write(content)
    report["blog"].append({"slug": slug, "date": date, "title": title, "src": f"blog/{entry}"})

# ---------- DOCS ----------
docs_src_dir = os.path.join(SRC, "docs")
docs_dst = os.path.join(DST, "src/content/docs")
os.makedirs(docs_dst, exist_ok=True)

for dp, dn, fns in os.walk(docs_src_dir):
    for fn in sorted(fns):
        if not fn.endswith(('.md', '.mdx')):
            continue
        src_path = os.path.join(dp, fn)
        rel = os.path.relpath(src_path, docs_src_dir)
        rel_noext = rel.rsplit('.', 1)[0]

        txt = open(src_path, encoding='utf-8').read()
        fm, body = parse_frontmatter(txt)

        out_dir = os.path.join(docs_dst, rel_noext)
        os.makedirs(out_dir, exist_ok=True)

        title = fm.get('title')
        if not title:
            # 从 H1 取
            m = re.search(r'^#\s+(.+)$', body, re.M)
            title = m.group(1) if m else rel_noext.split('/')[-1]
        title = title.strip().strip('"\'')

        out = ["---", f"title: {yaml_str(title)}"]
        if 'sidebar_position' in fm:
            out.append(f"sidebar_position: {fm['sidebar_position']}")
        if 'sidebar_label' in fm:
            out.append(f"sidebar_label: {yaml_str(fm['sidebar_label'].strip(chr(34)))}")
        out.append("---")
        content = "\n".join(out) + "\n" + body

        out_name = "index.mdx" if fn.endswith('.mdx') else "index.md"
        open(os.path.join(out_dir, out_name), "w", encoding='utf-8').write(content)
        report["docs"].append({"path": rel_noext, "title": title})

os.makedirs(os.path.join(DST, "scripts"), exist_ok=True)
json.dump(report, open(os.path.join(DST, "scripts/migration-report.json"), 'w'),
          ensure_ascii=False, indent=2)

print(f"blog: {len(report['blog'])} 篇")
print(f"docs: {len(report['docs'])} 篇")
print(f"warnings: {len(report['warnings'])}")
for w in report['warnings'][:20]:
    print("  ! " + w)
