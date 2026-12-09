#!/usr/bin/env python3
"""Check the links in the repository docs and in the wiki pages.

It reads every markdown file at the repo root, plus every file in docs/
and wiki/.

Checks:
- A relative link must point to a file that exists.
- A link that ends in "#anchor" must match a heading in the target file.
- A link to a GitHub page in this repo must point to a path that exists.
- Any other http(s) link must answer with a status below 400.

Exit code 1 means at least one link is broken.
No third-party modules are needed.
"""

from __future__ import annotations

import concurrent.futures
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = "https://github.com/jakej985-rgb/red-music-locker"
REPO_PREFIXES = (
    REPO_URL + "/blob/main/",
    REPO_URL + "/tree/main/",
)

SCANNED_DIRS = ("docs", "wiki")

LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
USER_AGENT = "red-music-locker-link-check"
TIMEOUT = 20
ATTEMPTS = 3


def read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


_anchor_cache: dict[str, set[str]] = {}


def anchors(path: str) -> set[str]:
    """Return the heading anchors that GitHub makes for a markdown file."""
    if path in _anchor_cache:
        return _anchor_cache[path]

    found: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in read(path).splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING.match(line)
        if not match:
            continue
        text = re.sub(r"`([^`]*)`", r"\1", match.group(2))
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"[^\w\s-]", "", text.lower()).replace(" ", "-")
        seen = counts.get(text, 0)
        found.add(text if seen == 0 else f"{text}-{seen}")
        counts[text] = seen + 1

    _anchor_cache[path] = found
    return found


def links_in(path: str) -> list[str]:
    out: list[str] = []
    in_fence = False
    for line in read(path).splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        out.extend(LINK.findall(line))
    return out


def local_target(base_dir: str, target: str) -> str | None:
    """Map a relative link to a file on disk, if there is one."""
    for candidate in (target, target + ".md", target + "/index.md"):
        path = os.path.normpath(os.path.join(base_dir, candidate))
        if os.path.isfile(path):
            return path
    return None


def http_status(url: str) -> int | str:
    for attempt in range(ATTEMPTS):
        request = urllib.request.Request(
            url, headers={"User-Agent": USER_AGENT}, method="GET"
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return response.status
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == ATTEMPTS - 1:
                return error.code
        except Exception as error:  # noqa: BLE001 - network errors of any kind
            if attempt == ATTEMPTS - 1:
                return str(error)
        time.sleep(2 * (attempt + 1))
    return "no answer"


def check(source: str, target: str) -> str | None:
    base_dir = os.path.dirname(os.path.join(ROOT, source))
    page, _, anchor = target.partition("#")

    if target.startswith(REPO_PREFIXES):
        rel = page.split("/main/", 1)[1]
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            return f"{source}: no such path in the repo: {rel}"
        if anchor and rel.endswith(".md") and anchor not in anchors(path):
            return f"{source}: no heading #{anchor} in {rel}"
        return None

    if target.startswith(("http://", "https://")):
        status = http_status(target)
        if not isinstance(status, int) or status >= 400:
            return f"{source}: {status} for {target}"
        return None

    if target.startswith("mailto:"):
        return None

    path = local_target(base_dir, page)
    if path is None:
        return f"{source}: no such file: {page}"
    if anchor and path.endswith(".md") and anchor not in anchors(path):
        return f"{source}: no heading #{anchor} in {page}"
    return None


def docs_files() -> list[str]:
    """Every markdown file at the repo root, plus docs/ and wiki/ at any depth."""
    found = [
        name
        for name in sorted(os.listdir(ROOT))
        if name.endswith(".md") and os.path.isfile(os.path.join(ROOT, name))
    ]
    for base in SCANNED_DIRS:
        for dirpath, _dirnames, names in os.walk(os.path.join(ROOT, base)):
            for name in sorted(names):
                if name.endswith(".md"):
                    path = os.path.join(dirpath, name)
                    found.append(os.path.relpath(path, ROOT))
    return found


def main() -> int:
    sources = docs_files()

    jobs: list[tuple[str, str]] = []
    for source in sources:
        for target in links_in(os.path.join(ROOT, source)):
            jobs.append((source, target))

    problems: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(check, source, target): (source, target) for source, target in jobs}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                problems.append(result)

    print(f"Checked {len(jobs)} links in {len(sources)} files.")
    if problems:
        print("\nBroken links:")
        for problem in sorted(problems):
            print(f"  - {problem}")
        return 1
    print("All links are good.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
