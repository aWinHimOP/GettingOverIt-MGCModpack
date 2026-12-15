# -*- coding: utf-8 -*-
"""
GitHub Actions：自动同步指定社区 mod 的 GitHub releases 到本站（社区 mod 分类）。

设计原则（用户要求）：
  · 只管列在 SOURCES 里的社区 mod（当前仅 EnglishMod），别的不碰。
  · 不改游戏版本号 / channels.json / 主 index.json / release 目录 / 源码 / APK。
  · 只写两个文件：mod/community/<file> 与 community/index.json，bot commit 带固定前缀。
  · 通过 GitHub Contents API 直接改 public 仓库（发布站在那里），不依赖本地电脑。

运行：
  · GitHub Actions：读 GITHUB_TOKEN / GITHUB_REPOSITORY，用 Contents API 提交。
  · 本地验证：python sync_community_mods.py --local  （只写本地 04_发布/发布站点/，不 push）
"""
import os
import sys
import json
import base64
import hashlib
import zipfile
import io
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timezone

# ── 源清单：只同步这里列出的社区 mod（要加新的就在这里加一条）────────
SOURCES = [
    {
        "repo": "luckycdev/EnglishMod",
        "asset": "EnglishMod.modpack",
        "file": "mod/community/EnglishMod.modpack",
    },
    {
        # ★ 联机包：只抓 .modpack asset（release 里还有 BepInEx5.zip / Server.zip，
        #   按 asset 名精确匹配 .modpack 会自动忽略它们）。
        #   目标文件名必须固定不带版本号 —— 客户端按 LocalName 匹配来做更新，
        #   带版本号会导致更新后 LocalName 变化、匹配失败（项目硬约定）。
        "repo": "Zonakkis/GOILauncher.Multiplayer",
        "asset": "GOILauncher.Multiplayer.modpack",
        "file": "mod/community/GOILauncher.Multiplayer.modpack",
    },
]
# ────────────────────────────────────────────────────────────────

API = "https://api.github.com"
UA = {"User-Agent": "MGCModpack-CommunitySync", "Accept": "application/vnd.github+json"}
BRANCH = "main"
INDEX_PATH = "community/index.json"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def size_text(n):
    if n <= 0:
        return ""
    if n < 1024:
        return str(n) + " B"
    if n < 1048576:
        return "%.1f KB" % (n / 1024.0)
    return "%.1f MB" % (n / 1048576.0)


def api_get(url, token=None):
    h = dict(UA)
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))


def api_get_content(repo, path, token):
    """返回 (bytes, sha)；404 返回 (b'', None)。"""
    url = "%s/repos/%s/contents/%s?ref=%s" % (
        API, repo, urllib.parse.quote(path, safe="/"), BRANCH)
    try:
        d = api_get(url, token)
        return base64.b64decode(d["content"]), d.get("sha")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return b"", None
        raise


def api_put(repo, path, content_bytes, sha, message, token):
    url = "%s/repos/%s/contents/%s" % (
        API, repo, urllib.parse.quote(path, safe="/"))
    body = {
        "message": message,
        "content": base64.b64encode(content_bytes).decode("ascii"),
        "branch": BRANCH,
    }
    if sha:
        body["sha"] = sha
    h = dict(UA)
    h["Authorization"] = "Bearer " + token
    h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers=h, method="PUT")
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def read_manifest(data):
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        m = json.loads(z.read("manifest.json").decode("utf-8-sig"))
        return {k: str(m.get(k) or "") for k in ("name", "version", "author", "description")}
    except Exception:
        return None


def fetch_upstream(src, token=None):
    # ★ GitHub Actions runner 是共享 IP，未认证的 API 请求只有 60 次/小时且很容易被用光
    #   （实测第一次 run 就 403 rate limit exceeded）。带上 GITHUB_TOKEN 后限流 5000 次/小时。
    releases = api_get("%s/repos/%s/releases" % (API, src["repo"]), token)
    if not releases:
        print("  ✗ 无 release:", src["repo"])
        return None
    rel = releases[0]
    assets = [a for a in rel.get("assets", [])
              if a.get("name", "").lower() == src["asset"].lower()]
    if not assets:
        print("  ✗ release 里没有 asset:", src["asset"])
        return None
    a = assets[0]
    dl = urllib.request.Request(a["browser_download_url"], headers=UA)
    with urllib.request.urlopen(dl, timeout=180) as r:
        data = r.read()
    got = sha256(data)
    expect = (a.get("digest") or "").replace("sha256:", "")
    if expect and got != expect:
        print("  ✗ sha256 不符: got", got, "expect", expect)
        return None
    man = read_manifest(data)
    if not man or not man["name"]:
        print("  ✗ manifest.json 读不到")
        return None
    print("  ✓ %s %s | %d bytes | sha=%s | %s v%s" % (
        rel.get("tag_name", ""), a["name"], len(data), got[:16],
        man["name"], man["version"]))
    return {"data": data, "sha256": got, "size": len(data),
            "manifest": man, "tag": rel.get("tag_name", "")}


def build_index(existing, fetched, now):
    """重建 community/index.json：保留非本脚本管理的包，只替换 SOURCES 里的条目。
       格式与 RepoEditor2.WriteCommunityIndex 一致。"""
    managed = {s["file"] for s in SOURCES}
    packs = [p for p in existing.get("packs", []) if p.get("file") not in managed]
    for src in SOURCES:
        v = fetched.get(src["file"])
        if not v:
            continue
        man = v["manifest"]
        packs.append({
            "kind": "mod",
            "name": man["name"],
            "version": man["version"],
            "author": man["author"],
            "description": man["description"],
            "file": src["file"],
            "sha256": v["sha256"],
            "size": v["size"],
            "sizeText": size_text(v["size"]),
            "uploadedAt": now,
        })
    packs.sort(key=lambda p: (p.get("kind", ""), p.get("file", "")))
    doc = {"schema": 1, "updatedAt": now, "packs": packs}
    return (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def main():
    local = "--local" in sys.argv
    repo = os.environ.get("GITHUB_REPOSITORY") or "aWinHimOP/GettingOverIt-MGCModpack"
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    print("模式:", "LOCAL" if local else "ACTIONS", "| repo:", repo)
    if not local and not token:
        print("✗ 缺 GITHUB_TOKEN")
        return 2

    # 1) 拉上游（只拉 SOURCES 里的）
    fetched = {}
    for src in SOURCES:
        print("拉取:", src["repo"])
        v = fetch_upstream(src, token)
        if v is None:
            return 2
        fetched[src["file"]] = v

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")

    if local:
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        site = os.path.join(root, "04_发布", "发布站点")
        idx_path = os.path.join(site, INDEX_PATH.replace("/", os.sep))
        existing = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else {"packs": []}
        changed = False
        for src in SOURCES:
            dest = os.path.join(site, src["file"].replace("/", os.sep))
            old = open(dest, "rb").read() if os.path.exists(dest) else b""
            if old != fetched[src["file"]]["data"]:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                open(dest, "wb").write(fetched[src["file"]]["data"])
                print("  写入:", src["file"])
                changed = True
            else:
                print("  已是最新:", src["file"])
        if changed:
            open(idx_path, "wb").write(build_index(existing, fetched, now))
            print("  已更新 community/index.json")
        return 0

    # 2) ACTIONS：读线上索引 + 各包现状
    idx_old, idx_sha = api_get_content(repo, INDEX_PATH, token)
    try:
        existing = json.loads(idx_old.decode("utf-8")) if idx_old else {"packs": []}
    except Exception as e:
        print("✗ 解析线上 community/index.json 失败:", e)
        return 2

    todo = []
    for src in SOURCES:
        old, sha = api_get_content(repo, src["file"], token)
        if old != fetched[src["file"]]["data"]:
            todo.append((src["file"], sha))
            print("  有更新:", src["file"], fetched[src["file"]]["sha256"][:16])
        else:
            print("  已是最新:", src["file"])

    # ★ 包内容没变化就直接收手：不刷新 updatedAt、不产生空 commit。
    #   （之前用 idx_old == idx_bytes 判断，但 updatedAt 每次都变 ⇒ 永远不等 ⇒ 每轮空转一次提交）
    if not todo:
        print("✓ 社区包已是最新，无需提交（索引不动，避免空 commit）")
        return 0

    idx_bytes = build_index(existing, fetched, now)

    # 3) 只 PUT 变化的文件 + 索引，commit 信息带固定前缀
    for path, sha in todo:
        api_put(repo, path, fetched[path]["data"], sha,
                "[community-sync] update " + os.path.basename(path), token)
        print("  PUT", path)
    api_put(repo, INDEX_PATH, idx_bytes, idx_sha,
            "[community-sync] refresh community/index.json", token)
    print("  PUT", INDEX_PATH)
    print("✓ 完成。Pages 自动重新部署；未改版本号/主索引/源码。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
