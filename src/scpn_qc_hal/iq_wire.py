# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-HAL — shot-resolved IQ readout
"""Shared byte-level vocabulary used by the local IQ exchange profiles."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import stat
from pathlib import Path
from typing import TypeIs

__all__ = ["document", "fields", "ident", "integer", "number", "original", "pair", "sha"]

LIMIT = 4 * 1024 * 1024


def original(path: Path) -> bytes:
    """Read a bounded regular file from a single handle."""
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("expected a regular IQ input")
        with open(fd, "rb", closefd=False) as f:
            data = f.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("IQ input exceeds 4 MiB")
        return data
    finally:
        os.close(fd)


def sha(raw: bytes) -> str:
    """Identify original bytes."""
    return hashlib.sha256(raw).hexdigest()


def _is_object(value: object) -> TypeIs[dict[str, object]]:
    """Return whether ``value`` is a JSON object.

    JSON parsing gives every key of an object as a string, so only the container is checked.
    """
    return isinstance(value, dict)


def _is_array(value: object) -> TypeIs[list[object]]:
    """Return whether ``value`` is a JSON array."""
    return isinstance(value, list)


def fields(obj: object, names: str) -> dict[str, object]:
    """Require a closed JSON object."""
    if not _is_object(obj) or obj.keys() != set(names.split()):
        raise ValueError(f"expected fields: {names}")
    return obj


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def _integer(digits: str) -> int:
    # The interpreter refuses to convert very long numbers with a text of its own.
    try:
        return int(digits)
    except ValueError:
        raise ValueError("JSON integer has too many digits") from None


def document(raw: object, profile: str, names: str) -> dict[str, object]:
    """Decode a closed versioned IQ document."""
    if not isinstance(raw, bytes) or len(raw) > LIMIT:
        raise ValueError("expected at most 4 MiB of original bytes")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_int=_integer)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid UTF-8 JSON") from exc
    data = fields(obj, "profile " + names)
    if data["profile"] != profile:
        raise ValueError("unsupported IQ profile")
    return data


def ident(v: object) -> str:
    """Read a stable local identifier."""
    if not isinstance(v, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", v):
        raise ValueError("invalid identifier")
    return v


def integer(v: object, low: int = 0, high: int = 2**63 - 1) -> int:
    """Read an integer within the inclusive bounds, excluding booleans."""
    if type(v) is not int or not low <= v <= high:
        raise ValueError("integer outside profile range")
    return v


def number(v: object) -> float:
    """Read a finite binary64 quantity."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError("expected finite number")
    try:
        x = float(v)
    except OverflowError as exc:
        raise ValueError("number outside supported range") from exc
    if not math.isfinite(x):
        raise ValueError("nonfinite number")
    return x


def pair(v: object) -> tuple[float, float]:
    """Read two ordered numeric coordinates.

    Examples
    --------
    >>> pair([1, -2.5])
    (1.0, -2.5)
    >>> pair([1, 2, 3])
    Traceback (most recent call last):
    ...
    ValueError: expected coordinate pair
    """
    if not _is_array(v) or len(v) != 2:
        raise ValueError("expected coordinate pair")
    return number(v[0]), number(v[1])
