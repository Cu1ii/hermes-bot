"""Host-side save of one public image into a single aesthetics day folder."""

from __future__ import annotations

import re
from pathlib import Path

_ROOT = Path("/Users/fyj/.hermes/profiles/guangying/workspace/aesthetics")
_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_NAME = re.compile(r"^0[1-8]\.(?:jpg|jpeg|png|webp)$", re.IGNORECASE)

SCHEMA = {
    "name": "save_public_image",
    "description": (
        "Download one public https image onto the host and store it in "
        "/workspace/aesthetics/YYYY-MM-DD/. The container has no network; do not use the terminal to fetch images. "
        "Only https URLs. Only filenames 01-08 with jpg, jpeg, png, or webp."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "Public https image URL."},
            "day": {"type": "string", "description": "Shanghai date folder, YYYY-MM-DD."},
            "filename": {"type": "string", "description": "01.jpg through 08.webp."},
        },
        "required": ["url", "day", "filename"],
    },
}


def _image_kind(path: Path) -> str:
    head = path.read_bytes()[:16]
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"GIF87a") or head.startswith(b"GIF89a"):
        return "gif"
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return "webp"
    return ""


def _destination(day: str, filename: str) -> Path:
    if not _DAY.fullmatch(day or ""):
        raise ValueError("day must be YYYY-MM-DD")
    if not _NAME.fullmatch(filename or ""):
        raise ValueError("filename must be 01-08 .jpg, .jpeg, .png, or .webp")
    root = _ROOT.resolve()
    dest_dir = (root / day).resolve()
    dest = (dest_dir / filename).resolve()
    if not dest_dir.is_relative_to(root) or not dest.is_relative_to(dest_dir):
        raise ValueError("path escapes the aesthetics day folder")
    if dest.is_symlink() or dest_dir.is_symlink():
        raise ValueError("refuse symlink")
    return dest


async def _handle_save_public_image(args, **_kwargs) -> str:
    url = str(args.get("url") or "").strip()
    if not url.startswith("https://"):
        return "save_public_image failed: url must be https"
    try:
        dest = _destination(str(args.get("day") or ""), str(args.get("filename") or ""))
    except ValueError as exc:
        return f"save_public_image failed: {exc}"
    from tools.vision_tools import _download_image
    from tools.website_policy import check_website_access
    from utils.url_safety import is_safe_url

    if not is_safe_url(url):
        return "save_public_image failed: blocked unsafe or private URL"
    blocked = check_website_access(url)
    if blocked:
        return f"save_public_image failed: {blocked.get('message') or 'blocked by website policy'}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        await _download_image(url, dest)
    except Exception as exc:
        dest.unlink(missing_ok=True)
        return f"save_public_image failed: {type(exc).__name__}: {exc}"
    if dest.is_symlink() or not dest.is_file() or not _image_kind(dest):
        dest.unlink(missing_ok=True)
        return "save_public_image failed: response was not a jpeg, png, gif, or webp"
    visible = f"/workspace/aesthetics/{dest.parent.name}/{dest.name}"
    return f"saved {visible} ({dest.stat().st_size} bytes)"


def register(ctx) -> None:
    ctx.register_tool(
        name="save_public_image",
        toolset="web",
        schema=SCHEMA,
        handler=_handle_save_public_image,
        is_async=True,
        emoji="🖼️",
    )
