"""Cross-platform output filename helpers."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from string import Formatter
from typing import Any

from .errors import TemplateError

ALLOWED_TEMPLATE_FIELDS = frozenset({"title", "uploader", "id", "date", "index", "total"})

_INVALID_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f]+')
_WINDOWS_RESERVED = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        "CLOCK$",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
)


def _truncate_utf8(text: str, max_bytes: int) -> str:
    if len(text.encode("utf-8")) <= max_bytes:
        return text
    return text.encode("utf-8")[:max_bytes].decode("utf-8", errors="ignore")


def sanitize_filename(value: str, *, max_chars: int = 150, max_bytes: int = 200) -> str:
    """Turn an arbitrary title into a safe filename stem.

    The limit is enforced in both characters and UTF-8 bytes so that CJK titles
    remain valid on filesystems with a 255-byte filename limit.
    """

    name = unicodedata.normalize("NFC", value)
    name = re.sub(r"\s+", " ", name)
    name = _INVALID_CHARS.sub("_", name)
    name = name.strip(" .")
    if not name:
        name = "audio"
    if len(name) > max_chars:
        name = name[:max_chars]
    name = _truncate_utf8(name, max_bytes).strip(" .")
    if not name:
        name = "audio"
    if name.split(".", 1)[0].upper() in _WINDOWS_RESERVED:
        name = f"_{name}"
    return name


def _template_fields(template: str) -> set[str]:
    fields: set[str] = set()
    try:
        parsed = list(Formatter().parse(template))
    except ValueError as exc:
        raise TemplateError(f"Invalid filename template: {exc}") from exc
    for _, field_name, _, _ in parsed:
        if field_name is None:
            continue
        if field_name not in ALLOWED_TEMPLATE_FIELDS:
            allowed = ", ".join(sorted(ALLOWED_TEMPLATE_FIELDS))
            raise TemplateError(
                f"Unknown filename template field {{{field_name}}}. Available fields: {allowed}."
            )
        fields.add(field_name)
    return fields


def validate_template(template: str) -> None:
    """Raise TemplateError if *template* uses unknown fields or bad syntax."""

    _template_fields(template)


def build_stem(template: str, fields: Mapping[str, Any], total: int) -> str:
    """Render the filename template and sanitize the result."""

    used_fields = _template_fields(template)
    if total > 1 and "index" not in used_fields:
        template = f"{template} [p{{index}}]"
    try:
        raw = template.format_map(dict(fields))
    except (KeyError, IndexError, ValueError) as exc:
        raise TemplateError(f"Could not render filename template: {exc}") from exc
    return sanitize_filename(raw)
