#!/usr/bin/env python3
"""Refresh .claude-plugin/marketplace.json from each plugin's upstream repo.

For every plugin whose source is an external git repo (github / git-subdir / url):
  * pins `sha` to the upstream default branch's latest commit, so the marketplace
    file changes whenever an original author pushes. That push is what makes
    claude.ai "Sync automatically" and Claude Code auto-update pick up the change.
  * re-scans the upstream repo for SKILL.md folders:
      - "full" plugins (default): the skill list becomes every skill upstream,
        so new skills appear and deleted ones drop out.
      - "curated" plugins (listed in CURATED below): your hand-picked subset is
        kept, minus any skill that no longer exists upstream.
Plugins with no explicit `skills` list, or with a local "./plugins/..." source,
only get the sha pin (or are left alone).

Usage: python3 scripts/refresh_marketplace.py [--dry-run]
"""
import json, subprocess, sys, tempfile, pathlib

MARKET = pathlib.Path(__file__).resolve().parent.parent / ".claude-plugin" / "marketplace.json"

# Plugins that are a hand-picked subset of a bigger upstream repo.
# Their skill lists are never expanded, only pruned of skills deleted upstream.
CURATED: set = {
}


def repo_url(src):
    r = src.get("repo") or src.get("url")
    if r.startswith(("http://", "https://", "git@")):
        return r
    return f"https://github.com/{r}.git"


def scan(url, ref=None):
    """Return (head_sha, set of dirs containing SKILL.md) without downloading blobs."""
    with tempfile.TemporaryDirectory() as d:
        cmd = ["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout"]
        if ref:
            cmd += ["--branch", ref]
        subprocess.run(cmd + [url, d], check=True, timeout=300)
        sha = subprocess.check_output(["git", "-C", d, "rev-parse", "HEAD"], text=True).strip()
        files = subprocess.check_output(["git", "-C", d, "ls-tree", "-r", "--name-only", "HEAD"], text=True).splitlines()
    dirs = {str(pathlib.PurePosixPath(f).parent) for f in files if pathlib.PurePosixPath(f).name == "SKILL.md"}
    return sha, dirs


def rel_skills(dirs, base):
    """SKILL.md dirs under `base`, as the './x' paths marketplace.json uses."""
    base = base.strip("/")
    out = set()
    for d in dirs:
        if base in ("", "."):
            rel = d
        elif d == base:
            rel = "."
        elif d.startswith(base + "/"):
            rel = d[len(base) + 1:]
        else:
            continue
        # Only top-level skill folders; deeper SKILL.md files are usually
        # examples, test fixtures or sandboxes, not real skills.
        if rel != "." and ("/" in rel or rel.startswith((".", "_"))):
            continue
        out.add("./" if rel == "." else "./" + rel)
    return out


def main():
    dry = "--dry-run" in sys.argv
    data = json.loads(MARKET.read_text())
    changed = []
    for p in data["plugins"]:
        src = p["source"]
        if not isinstance(src, dict) or src.get("source") not in ("github", "git-subdir", "url"):
            continue
        name = p["name"]
        try:
            sha, dirs = scan(repo_url(src), src.get("ref"))
        except Exception as e:  # keep going; one broken upstream shouldn't block the rest
            print(f"!! {name}: could not fetch upstream ({e})")
            continue
        notes = []
        if src.get("sha") != sha:
            src["sha"] = sha
            notes.append(f"sha -> {sha[:7]}")
        if isinstance(p.get("skills"), list):
            upstream = rel_skills(dirs, src.get("path", "") if src.get("source") == "git-subdir" else "")
            old = list(p["skills"])
            if name in CURATED:
                new = [s for s in old if s in upstream]
            else:
                new = sorted(upstream, key=lambda s: (s != "./", s))
            if new and new != old:
                added = sorted(set(new) - set(old))
                removed = sorted(set(old) - set(new))
                p["skills"] = new
                if added:
                    notes.append("added " + ", ".join(added))
                if removed:
                    notes.append("removed " + ", ".join(removed))
            elif not new:
                notes.append("upstream has no matching skills; list left unchanged")
        if notes:
            changed.append(f"{name}: " + "; ".join(notes))
    print("\n".join(changed) or "Everything already up to date.")
    if changed and not dry:
        MARKET.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
