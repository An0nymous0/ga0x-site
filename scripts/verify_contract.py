#!/usr/bin/env python3
"""
契约验收脚本 —— ARCHITECTURE.md §6 的代码化。

用法：
    python3 scripts/verify_contract.py                 # 用本地缓存的基线
    python3 scripts/verify_contract.py --refresh       # 重新从线上拉 sitemap
    python3 scripts/verify_contract.py --baseline FILE # 指定基线文件

退出码：
    0 = 全部通过
    1 = 有验收项失败（CI 应据此阻断发布）
"""
import argparse
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
BASELINE = os.path.join(ROOT, "scripts", "url-baseline.txt")
SITE = "https://www.ga0x.com"

# ── 基线：线上已发布的规范 URL ────────────────────────────────
def fetch_baseline():
    req = urllib.request.Request(SITE + "/sitemap.xml",
                                 headers={"User-Agent": "ga0x-contract-verify"})
    with urllib.request.urlopen(req, timeout=20) as r:
        xml = r.read().decode("utf-8", "ignore")
    return re.findall(r"<loc>([^<]+)</loc>", xml)


def load_baseline(refresh=False):
    if refresh or not os.path.exists(BASELINE):
        urls = fetch_baseline()
        with open(BASELINE, "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(urls)) + "\n")
        print(f"[baseline] 已刷新，{len(urls)} 条 -> {os.path.relpath(BASELINE, ROOT)}")
    return [u for u in open(BASELINE, encoding="utf-8").read().split() if u]


# ── 自动生成页：不在 URL 契约保护范围内（ARCHITECTURE §1.5）──
AUTO_GENERATED = re.compile(r"/tags(/|$)|/blog/(archive|authors|page/\d+)$|/search$|/markdown-page$")


def is_protected(url):
    path = re.sub(r"^" + re.escape(SITE), "", url) or "/"
    return not AUTO_GENERATED.search(path)


# ── 产物采集 ─────────────────────────────────────────────────
def collect_dist_urls():
    """按 GitHub Pages 语义把 dist 里的 .html 映射成 URL。"""
    urls = set()
    for dp, _, fns in os.walk(DIST):
        for fn in fns:
            if not fn.endswith(".html"):
                continue
            rel = os.path.relpath(os.path.join(dp, fn), DIST).replace(os.sep, "/")
            u = "/" + rel
            u = re.sub(r"/index\.html$", "/", u)
            u = re.sub(r"\.html$", "", u)
            urls.add(u)
    return urls


def norm(url):
    return re.sub(r"^" + re.escape(SITE), "", url) or "/"


# ── 验收项 ───────────────────────────────────────────────────
def check_url_baseline(baseline):
    """§6.1 URL 基线零丢失"""
    produced = collect_dist_urls()
    protected = [norm(u) for u in baseline if is_protected(u)]
    missing = sorted(set(protected) - produced)
    return len(missing) == 0, f"protected={len(protected)} produced={len(produced)} missing={len(missing)}", missing


def check_case(baseline):
    """§6.2 大小写严格一致"""
    produced = collect_dist_urls()
    lower_map = {u.lower(): u for u in produced}
    bad = []
    for u in baseline:
        if not is_protected(u):
            continue
        p = norm(u)
        if p in produced:
            continue
        got = lower_map.get(p.lower())
        if got and got != p:
            bad.append((p, got))
    return len(bad) == 0, f"case_mismatch={len(bad)}", bad


def check_markdown_pairs():
    """§6.3 .md 出口一一对应（仅内容页，导航页豁免）"""
    NAV = {"/", "/blog", "/docs", "/404", "/search"}
    md, html = set(), set()
    for dp, _, fns in os.walk(DIST):
        for fn in fns:
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, DIST).replace(os.sep, "/")
            if fn.endswith(".md"):
                md.add(rel[:-3])
            elif fn.endswith(".html") and not rel.startswith("404"):
                html.add(rel[:-5])
    nav = {n.lstrip("/") for n in NAV} | {"index"}
    no_html = sorted(md - html)
    no_md = sorted(html - md - nav)
    ok = not no_html and not no_md
    return ok, f"md={len(md)} html={len(html)} md无html={len(no_html)} html无md={len(no_md)}", (no_html + no_md)[:10]


def check_llms_txt(expected_count=None):
    """§6.4 llms.txt 覆盖全量（对照内容页数量，比对照 URL 更准）"""
    p = os.path.join(DIST, "llms.txt")
    if not os.path.exists(p):
        return False, "llms.txt 缺失", []
    with open(p, encoding="utf-8") as source:
        txt = source.read()
    entries = len(re.findall(r"^- \[", txt, re.MULTILINE))
    if expected_count is None:
        expected_count = count_content_pages()
    ok = entries == expected_count
    return ok, f"entries={entries} content_pages={expected_count}", []


def count_content_pages():
    """src/content 下的内容页总数（blog + docs）"""
    total = 0
    for kind in ("blog", "docs"):
        base = os.path.join(ROOT, "src", "content", kind)
        for _, _, fns in os.walk(base):
            total += sum(1 for f in fns if f.startswith("index."))
    return total


def check_pages_files(baseline):
    """§6.5 Pages 必需文件与 sitemap.xml 出口"""
    needed = [".nojekyll", "CNAME", "404.html", "robots.txt", "index.html", "sitemap.xml"]
    missing = [n for n in needed if not os.path.exists(os.path.join(DIST, n))]
    if missing:
        return False, f"checked={len(needed)} missing={missing}", missing

    try:
        root = ET.parse(os.path.join(DIST, "sitemap.xml")).getroot()
        locs = [
            element.text.strip()
            for element in root.iter()
            if element.tag.rsplit("}", 1)[-1] == "loc" and element.text and element.text.strip()
        ]
    except (ET.ParseError, OSError) as exc:
        return False, f"checked={len(needed)} sitemap_invalid={exc}", ["sitemap.xml"]

    def canonical_root(url):
        return SITE if url == SITE + "/" else url

    protected = {canonical_root(u) for u in baseline if is_protected(u)}
    sitemap_urls = {canonical_root(u) for u in locs}
    duplicate_count = len(locs) - len(sitemap_urls)
    trailing_slash = [
        u for u in locs
        if u != SITE and u.endswith("/")
    ]
    forbidden = [u for u in locs if u.endswith((".md", "/llms.txt", "/404"))]
    missing_protected = sorted(protected - sitemap_urls)
    invalid = trailing_slash + forbidden
    ok = bool(locs) and duplicate_count == 0 and not missing_protected and not invalid
    detail = (
        f"checked={len(needed)} missing=[] sitemap_locs={len(locs)} "
        f"protected_missing={len(missing_protected)} duplicates={duplicate_count} "
        f"invalid={len(invalid)}"
    )
    samples = (missing_protected + invalid + ["duplicate loc"] * min(duplicate_count, 1))[:10]
    return ok, detail, samples


# ── 主流程 ───────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="重新从线上拉 sitemap 作基线")
    ap.add_argument("--baseline", help="指定基线文件")
    args = ap.parse_args()

    global BASELINE
    if args.baseline:
        BASELINE = args.baseline

    if not os.path.isdir(DIST):
        print(f"✗ dist/ 不存在，先跑构建：{DIST}")
        return 1

    baseline = load_baseline(args.refresh)
    protected_total = sum(1 for u in baseline if is_protected(u))

    results = []
    results.append(("§6.1 URL 基线零丢失", *check_url_baseline(baseline)))
    results.append(("§6.2 大小写严格一致", *check_case(baseline)))
    results.append(("§6.3 .md 出口一一对应", *check_markdown_pairs()))
    results.append(("§6.4 llms.txt 覆盖全量", *check_llms_txt()))
    results.append(("§6.5 Pages 必需文件", *check_pages_files(baseline)))

    print(f"\n基线：{len(baseline)} 条（受保护区 {protected_total} 条）\n")
    failed = 0
    for name, ok, detail, samples in results:
        print(f"{'✓' if ok else '✗'} {name:26s} {detail}")
        if not ok:
            failed += 1
            for s in samples[:8]:
                print(f"      {s}")

    print()
    if failed:
        print(f"✗ {failed} 项验收失败")
        return 1
    print("✓ 契约验收全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
