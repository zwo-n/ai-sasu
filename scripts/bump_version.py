#!/usr/bin/env python3
"""저장소 버전을 한 번에 바꾼다: python3 scripts/bump_version.py 0.5.1

플러그인(plugin.json·marketplace.json)과 데스크톱 앱(package.json·package-lock.json)이
같은 번호를 쓴다. 번호만 바꾸고 다른 줄은 건드리지 않는다.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def files():
    return {
        "plugin": ROOT / ".claude-plugin" / "plugin.json",
        "marketplace": ROOT / ".claude-plugin" / "marketplace.json",
        "package": ROOT / "desktop" / "package.json",
        "lock": ROOT / "desktop" / "package-lock.json",
    }


def read_versions():
    """파일마다 지금 적힌 번호. lock 은 맨 위와 packages[""] 두 곳."""
    f = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in files().items()}
    return {
        "plugin": f["plugin"]["version"],
        "marketplace": f["marketplace"]["plugins"][0]["version"],
        "package": f["package"]["version"],
        "lock": f["lock"]["version"],
        "lock-root": f["lock"]["packages"][""]["version"],
    }


def bump(new):
    if not SEMVER.match(new):
        raise SystemExit(f"버전은 0.5.1 처럼 숫자 세 자리여야 합니다: {new!r}")
    old = read_versions()
    # 전부 바꿔 보고 문제가 없을 때만 한꺼번에 쓴다. 중간에 실패해도 일부 파일만 바뀌지 않게.
    out = {}
    for path in files().values():
        text = path.read_text(encoding="utf-8")
        # 이 파일들의 "version" 은 모두 우리 번호다 (lock 은 맨 위와 packages[""] 의 첫 version 만)
        limit = 2 if path.name == "package-lock.json" else 0
        text, n = re.subn(r'("version":\s*")[^"]+(")', rf"\g<1>{new}\g<2>", text, count=limit)
        if n == 0:
            raise SystemExit(f"{path}: version 을 찾지 못했습니다. 아무 파일도 바꾸지 않았습니다")
        out[path] = text
    for path, text in out.items():
        path.write_text(text, encoding="utf-8")
    after = read_versions()
    if set(after.values()) != {new}:
        raise SystemExit(f"번호가 엇갈렸습니다: {after}")
    print(f"{sorted(set(old.values()))} → {new}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("사용법: python3 scripts/bump_version.py 0.5.1")
    bump(sys.argv[1])
