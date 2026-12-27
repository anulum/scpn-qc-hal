# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-HAL — IQ wire vocabulary tests
"""Tests of the byte-level vocabulary shared by the IQ exchange profiles."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

import pytest

from scpn_qc_hal.iq_wire import LIMIT, document, fields, ident, integer, number, original, pair, sha


def test_original_reads_a_regular_file_up_to_the_exact_limit(tmp_path: Path) -> None:
    """A regular file of exactly 4 MiB is read; one byte more is refused."""
    path = tmp_path / "input.bin"
    path.write_bytes(b"x" * LIMIT)
    assert original(path) == b"x" * LIMIT
    path.write_bytes(b"x" * (LIMIT + 1))
    with pytest.raises(ValueError, match="IQ input exceeds 4 MiB"):
        original(path)
    with pytest.raises(ValueError, match="expected a regular IQ input"):
        original(tmp_path)
    with pytest.raises(OSError):
        original(tmp_path / "absent")


def test_original_refuses_a_named_pipe_without_blocking(tmp_path: Path) -> None:
    """A named pipe is not a regular file and is refused at once."""
    fifo = tmp_path / "events"
    os.mkfifo(fifo)
    with pytest.raises(ValueError, match="expected a regular IQ input"):
        original(fifo)


def test_sha_identifies_the_exact_bytes() -> None:
    """The identity is the SHA-256 of the bytes as given."""
    assert sha(b"abc") == hashlib.sha256(b"abc").hexdigest()
    assert sha(b"abc") != sha(b"abc ")


def test_fields_require_a_closed_object() -> None:
    """Exactly the named fields are required; a non-object, a missing or an extra field is refused."""
    assert fields({"a": 1, "b": 2}, "a b") == {"a": 1, "b": 2}
    for value in (["a", "b"], {"a": 1}, {"a": 1, "b": 2, "c": 3}):
        with pytest.raises(ValueError, match="expected fields: a b"):
            fields(value, "a b")


def test_document_decodes_one_closed_versioned_object() -> None:
    """The profile and the closed field set are checked; the size limit is exact."""
    assert document(b'{"profile": "p.v1", "a": 1}', "p.v1", "a") == {"profile": "p.v1", "a": 1}
    padded = b'{"profile": "p.v1", "a": 1}'.ljust(LIMIT)
    assert document(padded, "p.v1", "a")["a"] == 1
    oversized: list[Any] = [padded + b" ", '{"profile": "p.v1", "a": 1}']
    for refused in oversized:
        with pytest.raises(ValueError, match="expected at most 4 MiB of original bytes"):
            document(refused, "p.v1", "a")
    for raw in (b"\xff", b"[" * 200000, b"{"):
        with pytest.raises(ValueError, match="invalid UTF-8 JSON"):
            document(raw, "p.v1", "a")
    with pytest.raises(ValueError, match="^JSON integer has too many digits$"):
        document(b'{"profile": "p.v1", "a": ' + b"9" * 5000 + b"}", "p.v1", "a")
    with pytest.raises(ValueError, match="duplicate JSON key"):
        document(b'{"profile": "p.v1", "profile": "p.v1", "a": 1}', "p.v1", "a")
    with pytest.raises(ValueError, match="unsupported IQ profile"):
        document(b'{"profile": "p.v2", "a": 1}', "p.v1", "a")
    with pytest.raises(ValueError, match="expected fields: profile a"):
        document(b'{"profile": "p.v1"}', "p.v1", "a")


def test_identifier_is_a_bounded_ascii_name() -> None:
    """1 to 128 letters, digits, hyphens, dots or underscores, starting with a letter or digit."""
    assert ident("A") == "A"
    assert ident("a" * 128) == "a" * 128
    for value in ("", "a" * 129, "-a", "a b", 7, None):
        with pytest.raises(ValueError, match="invalid identifier"):
            ident(value)


def test_integer_is_exact_at_its_inclusive_bounds() -> None:
    """A true integer within the inclusive bounds; booleans and neighbours outside are refused."""
    assert (integer(0), integer(2**63 - 1), integer(5, 5, 5), integer(7, 5), integer(3, 0, 3)) == (
        0,
        2**63 - 1,
        5,
        7,
        3,
    )
    for value, low, high in (
        (-1, 0, 9),
        (10, 0, 9),
        (True, 0, 9),
        (1.0, 0, 9),
        ("1", 0, 9),
        (2**63, 0, 2**63 - 1),
    ):
        with pytest.raises(ValueError, match="integer outside profile range"):
            integer(value, low, high)


def test_number_is_a_finite_binary64_quantity() -> None:
    """Integers and floats are read as finite floats; booleans, text, huge and non-finite values are refused."""
    assert (number(1), number(-2.5)) == (1.0, -2.5)
    for value in (True, "1.0", None, [1]):
        with pytest.raises(ValueError, match="expected finite number"):
            number(value)
    with pytest.raises(ValueError, match="number outside supported range"):
        number(10**400)
    for extreme in (float("inf"), float("-inf"), float("nan")):
        with pytest.raises(ValueError, match="nonfinite number"):
            number(extreme)


def test_pair_is_exactly_two_numbers() -> None:
    """Two ordered numeric coordinates; another length or a non-list is refused."""
    assert pair([1, -2.5]) == (1.0, -2.5)
    for value in ([1], [1, 2, 3], (1, 2), "12"):
        with pytest.raises(ValueError, match="expected coordinate pair"):
            pair(value)
    with pytest.raises(ValueError, match="expected finite number"):
        pair([1, "2"])
