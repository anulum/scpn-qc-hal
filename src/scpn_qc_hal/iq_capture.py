# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-HAL — shot-resolved IQ readout
"""Read one bounded, revision-bound raw or integrated IQ capture."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO, TypeIs

from .iq_wire import document, fields, ident, integer, number, original, pair, sha

__all__ = ["Block", "Capture", "Shot", "load_capture", "main"]

#: Identifier of the JSON Schema of the readback, hosted in ``schemas/`` and packaged.
SCHEMA_ID = "scpn_qc_hal.iq_capture_readback.v1"


@dataclass(frozen=True)
class Shot:
    """One acquisition with its preparation label and optional instrument decision."""

    shot_id: str
    prepared: int
    i: float
    q: float
    instrument: int | None  # 2 denotes explicit abstention


@dataclass(frozen=True)
class Block:
    """Shots sharing the declared acquisition block and cooldown."""

    block_id: str
    cooldown: str
    acquired_ns: int
    shots: tuple[Shot, ...]


@dataclass(frozen=True)
class Capture:
    """Validated local acquisition and its source identity."""

    metadata_sha256: str
    capture_sha256: str
    clock: str
    calibration: str
    channel: str
    protocol: str
    permissions_ref: str
    evidence: str
    epoch: str
    representation: str
    blocks: tuple[Block, ...]


def _integrate(
    values: object, start: int, stop: int, weights: list[tuple[float, float]]
) -> tuple[float, float]:
    if not _is_array(values) or not stop <= len(values) <= 4096:
        raise ValueError("waveform does not cover integration window or exceeds limit")
    samples = [pair(x) for x in values]
    try:
        products = [
            complex(*z) * complex(*w).conjugate()
            for z, w in zip(samples[start:stop], weights, strict=True)
        ]
        return (
            number(math.fsum(z.real for z in products) / len(weights)),
            number(math.fsum(z.imag for z in products) / len(weights)),
        )
    except ArithmeticError as exc:
        raise ValueError("integration outside supported range") from exc


def _is_array(value: object) -> TypeIs[list[object]]:
    """Return whether ``value`` is a JSON array."""
    return isinstance(value, list)


def _window(meta: dict[str, object]) -> tuple[int, int, list[tuple[float, float]]]:
    """Read the half-open integration window and one non-zero weight per sample in it."""
    window = meta["window_samples"]
    if not _is_array(window) or len(window) != 2:
        raise ValueError("expected half-open integration window")
    start = integer(window[0], 0, 4095)
    stop = integer(window[1], start + 1, 4096)
    raw_weights = meta["weights"]
    if not _is_array(raw_weights) or len(raw_weights) != stop - start:
        raise ValueError("weights do not match integration window")
    weights = [pair(w) for w in raw_weights]
    if not any(i or q for i, q in weights):
        raise ValueError("all weights are zero")
    return start, stop, weights


def _shots(
    rows: list[object],
    mode: str,
    window: tuple[int, int, list[tuple[float, float]]],
    shot_ids: set[str],
) -> tuple[Shot, ...]:
    """Read one block's shots; shot identifiers are unique across the whole capture."""
    start, stop, weights = window
    shots: list[Shot] = []
    for item in rows:
        row = fields(item, "shot_id prepared instrument values")
        sid = ident(row["shot_id"])
        if sid in shot_ids:
            raise ValueError("duplicate shot")
        shot_ids.add(sid)
        observed = row["instrument"]
        decision = (
            None if observed is None else 2 if observed == "abstain" else integer(observed, 0, 1)
        )
        i, q = (
            pair(row["values"])
            if mode == "integrated"
            else _integrate(row["values"], start, stop, weights)
        )
        shots.append(Shot(sid, integer(row["prepared"], 0, 1), i, q, decision))
    return tuple(shots)


def _blocks(
    items: object,
    calibration: str,
    mode: str,
    window: tuple[int, int, list[tuple[float, float]]],
) -> tuple[Block, ...]:
    """Read 1 to 256 blocks under one calibration, with at most 16,384 shots in all."""
    if not _is_array(items) or not 1 <= len(items) <= 256:
        raise ValueError("expected 1 to 256 acquisition blocks")
    block_ids: set[str] = set()
    shot_ids: set[str] = set()
    blocks: list[Block] = []
    for item in items:
        block = fields(item, "block_id cooldown calibration acquired_ns shots")
        bid = ident(block["block_id"])
        if bid in block_ids or block["calibration"] != calibration:
            raise ValueError("duplicate block or mixed calibration")
        block_ids.add(bid)
        rows = block["shots"]
        if not _is_array(rows) or not rows or len(shot_ids) + len(rows) > 16384:
            raise ValueError("empty block or too many shots")
        shots = _shots(rows, mode, window, shot_ids)
        blocks.append(Block(bid, ident(block["cooldown"]), integer(block["acquired_ns"]), shots))
    return tuple(blocks)


def load_capture(metadata: bytes, capture: bytes) -> Capture:
    """Validate source metadata and return a normalized, shot-resolved capture.

    Examples
    --------
    Metadata that is not strict UTF-8 JSON is refused before anything else is read:

    >>> load_capture(b"not json", b"{}")
    Traceback (most recent call last):
    ...
    ValueError: invalid UTF-8 JSON
    """
    m = document(
        metadata,
        "iq-acquisition.v1",
        "channel calibration clock protocol permissions_ref evidence unit axes sample_rate_hz window_samples convention weights",
    )
    c = document(capture, "iq-shots.v1", "metadata_sha256 epoch representation blocks")
    meta_sha = sha(metadata)
    if c["metadata_sha256"] != meta_sha:
        raise ValueError("capture uses different acquisition metadata")
    if m["unit"] != "V" or m["axes"] != "I+jQ" or m["convention"] != "mean_z_conj_w":
        raise ValueError("unsupported IQ unit, axes or weight convention")
    evidence = ident(m["evidence"])
    mode = ident(c["representation"])
    if evidence not in ("simulated", "measured") or mode not in ("raw", "integrated"):
        raise ValueError("unknown evidence or representation")
    calibration = ident(m["calibration"])
    integer(m["sample_rate_hz"], 1)
    blocks = _blocks(c["blocks"], calibration, mode, _window(m))
    return Capture(
        meta_sha,
        sha(capture),
        ident(m["clock"]),
        calibration,
        ident(m["channel"]),
        ident(m["protocol"]),
        ident(m["permissions_ref"]),
        evidence,
        ident(c["epoch"]),
        mode,
        blocks,
    )


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Verify the acquisition and print its public readback.

    Parameters
    ----------
    argv : sequence of str or None, optional
        ``METADATA CAPTURE``, the two input files. Defaults to the process arguments.
    output : text stream or None, optional
        Report destination, defaulting to standard output.

    Returns
    -------
    int
        0 with the readback; 2 with an ``inadmissible`` report naming the reason.
        A malformed invocation exits 2 through the argument parser.
    """
    stream = sys.stdout if output is None else output
    parser = argparse.ArgumentParser(prog="scpn-qc-hal iq-capture read", description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args(argv)
    try:
        c = load_capture(original(args.metadata), original(args.capture))
    except (OSError, ValueError) as exc:
        reason = "cannot read input" if isinstance(exc, OSError) else str(exc)
        stream.write(json.dumps({"status": "inadmissible", "reason": reason}) + "\n")
        return 2
    stream.write(
        json.dumps(
            {
                "profile": "iq-capture-readback.v1",
                "metadata_sha256": c.metadata_sha256,
                "capture_sha256": c.capture_sha256,
                "epoch": c.epoch,
                "channel": c.channel,
                "evidence": c.evidence,
                "representation": c.representation,
                "blocks": len(c.blocks),
                "shots": sum(len(b.shots) for b in c.blocks),
            },
            sort_keys=True,
        )
        + "\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
