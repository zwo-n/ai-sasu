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


def read_versions(texts=None):
    """파일마다 적힌 번호. lock 은 맨 위와 packages[""] 두 곳.
    texts({키: 내용}) 를 주면 디스크 대신 그 내용을 읽는다 (쓰기 전 검사용)."""
    paths = files()
    texts = texts or {k: p.read_text(encoding="utf-8") for k, p in paths.items()}
    f = {k: json.loads(t) for k, t in texts.items()}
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
    # 전부 바꿔 보고 → 메모리에서 검사하고 → 그때만 한꺼번에 쓴다. 실패하면 디스크는 그대로.
    paths = files()
    out = {}
    for key, path in paths.items():
        text = path.read_text(encoding="utf-8")
        # 바꿀 곳을 정확히 센다: 각 파일 첫 version 하나, lock 은 맨 위와 packages[""] 두 곳.
        # 다른 설정에 "version" 키가 생겨도 건드리지 않는다.
        limit = 2 if key == "lock" else 1
        text, n = re.subn(r'("version":\s*")[^"]+(")', rf"\g<1>{new}\g<2>", text, count=limit)
        if n == 0:
            raise SystemExit(f"{path}: version 을 찾지 못했습니다. 아무 파일도 바꾸지 않았습니다")
        out[key] = text
    try:
        after = read_versions(out)  # lock 의 앞 두 곳만 바꾼다는 가정도 여기서 같이 확인된다
    except (ValueError, KeyError) as e:
        raise SystemExit(f"바꾼 내용을 읽지 못했습니다({e}). 아무 파일도 바꾸지 않았습니다")
    if set(after.values()) != {new}:
        raise SystemExit(f"번호가 엇갈립니다: {after}. 아무 파일도 바꾸지 않았습니다")
    for key, text in out.items():
        paths[key].write_text(text, encoding="utf-8")
    print(f"{sorted(set(old.values()))} → {new}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("사용법: python3 scripts/bump_version.py 0.5.1")
    bump(sys.argv[1])
