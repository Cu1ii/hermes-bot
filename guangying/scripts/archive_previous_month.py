#!/usr/bin/env python3
"""Zip finished 光影日报 months, then delete originals only after the zip verifies.

Stdout empty means nothing to do (cron stays silent). Never follows symlinks.
Only day directories under the guangying aesthetics workspace are eligible.
The current Asia/Shanghai month is never touched.
"""

from __future__ import annotations

import os
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path("/Users/fyj/.hermes/profiles/guangying/workspace/aesthetics").resolve()
ARCHIVE = ROOT / "archive"
TZ = ZoneInfo("Asia/Shanghai")
DAY_NAME = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def month_key(year: int, month: int) -> int:
    return year * 12 + month


def collect_files(day: Path) -> list[Path]:
    if day.is_symlink() or not day.is_dir():
        fail(f"refuse symlink or non-directory: {day.name}")
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(day, followlinks=False):
        current = Path(dirpath)
        if current.is_symlink() or not inside(current, day):
            fail(f"refuse escaped directory: {current}")
        dirnames[:] = [name for name in dirnames if not (current / name).is_symlink()]
        for name in filenames:
            file_path = current / name
            if file_path.is_symlink() or not file_path.is_file():
                fail(f"refuse symlink or special file: {file_path}")
            if not inside(file_path, day):
                fail(f"refuse escaped file: {file_path}")
            found.append(file_path)
    if not found or not (day / "index.html").is_file():
        fail(f"refuse day without index.html: {day.name}")
    return found


def zip_month(year: int, month: int, days: list[Path]) -> None:
    label = f"{year:04d}-{month:02d}"
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    if ARCHIVE.is_symlink() or not inside(ARCHIVE, ROOT):
        fail("archive directory is not inside aesthetics")
    dest = ARCHIVE / f"{label}.zip"
    partial = ARCHIVE / f".{label}.zip.partial"
    if dest.is_symlink() or partial.is_symlink():
        fail(f"refuse symlink zip: {label}")
    expected: list[tuple[str, Path, int]] = []
    for day in days:
        for file_path in collect_files(day):
            rel = file_path.relative_to(ROOT).as_posix()
            if rel.startswith("/") or ".." in rel.split("/"):
                fail(f"refuse unsafe zip name: {rel}")
            expected.append((rel, file_path, file_path.stat().st_size))
    with zipfile.ZipFile(partial, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for rel, file_path, _size in expected:
            handle.write(file_path, arcname=rel)
    _verify(partial, expected)
    os.replace(partial, dest)
    _verify(dest, expected)
    for rel, file_path, size in expected:
        if file_path.is_symlink() or not file_path.is_file():
            fail(f"source changed before delete: {rel}")
        if not inside(file_path, ROOT / rel.split("/")[0]):
            fail(f"refuse delete outside day: {rel}")
        if file_path.stat().st_size != size:
            fail(f"source size changed before delete: {rel}")
        file_path.unlink()
    for day in days:
        for dirpath, dirnames, filenames in os.walk(day, topdown=False, followlinks=False):
            current = Path(dirpath)
            if filenames or dirnames:
                fail(f"refuse to delete non-empty leftover: {current}")
            if current.is_symlink() or not inside(current, ROOT):
                fail(f"refuse to remove: {current}")
            current.rmdir()
    print(f"compressed {label}: {len(days)} days -> archive/{label}.zip; originals deleted")


def _verify(zip_path: Path, expected: list[tuple[str, Path, int]]) -> None:
    with zipfile.ZipFile(zip_path) as handle:
        infos = {info.filename: info for info in handle.infolist() if not info.is_dir()}
        if len(infos) != len(expected):
            fail(f"zip count mismatch: {zip_path.name}")
        for rel, _file_path, size in expected:
            info = infos.get(rel)
            if info is None or info.file_size != size:
                fail(f"zip missing or size mismatch: {rel}")
            with handle.open(info) as payload:
                if len(payload.read()) != size:
                    fail(f"zip unreadable: {rel}")


def main() -> None:
    now = datetime.now(TZ)
    current = month_key(now.year, now.month)
    if not ROOT.exists():
        return
    if ROOT.is_symlink() or not ROOT.is_dir():
        fail("aesthetics root is not a real directory")
    grouped: dict[tuple[int, int], list[Path]] = {}
    for child in sorted(ROOT.iterdir(), key=lambda path: path.name):
        if child.name == "archive":
            continue
        match = DAY_NAME.fullmatch(child.name)
        if match is None:
            continue
        year, month, _day = (int(part) for part in match.groups())
        if month < 1 or month > 12:
            continue
        if month_key(year, month) >= current:
            continue
        grouped.setdefault((year, month), []).append(child)
    for key in sorted(grouped):
        zip_month(key[0], key[1], grouped[key])


if __name__ == "__main__":
    main()
