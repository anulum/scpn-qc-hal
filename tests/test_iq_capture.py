# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-HAL — single-shot IQ capture tests
"""Tests of the IQ capture reader: integration, identity, refusals and the readback."""

from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import subprocess
import sys
from importlib import resources
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from jsonschema.protocols import Validator

from scpn_qc_hal.iq_capture import SCHEMA_ID, Block, Capture, Shot, load_capture, main

ROOT = Path(__file__).resolve().parents[1]
COVERED = [
    *(sys.executable, "-m", "coverage", "run"),
    *("--branch", "--parallel-mode", "--source=src"),
]
EX = ROOT / "examples/iq-capture"
SCHEMA_PATH = ROOT / "schemas" / f"{SCHEMA_ID}.schema.json"
META: dict[str, Any] = json.loads((EX / "metadata.json").read_bytes())
CAP: dict[str, Any] = json.loads((EX / "capture.json").read_bytes())


def _read(
    meta: dict[str, Any] | None = None, cap: dict[str, Any] | None = None, **updates: object
) -> Capture:
    metadata = json.dumps(META if meta is None else meta).encode()
    capture = {
        **(CAP if cap is None else cap),
        "metadata_sha256": hashlib.sha256(metadata).hexdigest(),
        **updates,
    }
    return load_capture(metadata, json.dumps(capture).encode())


def _meta(**changes: object) -> dict[str, Any]:
    return {**copy.deepcopy(META), **changes}


def _cap() -> dict[str, Any]:
    return copy.deepcopy(CAP)


def _refused(
    reason: str,
    meta: dict[str, Any] | None = None,
    cap: dict[str, Any] | None = None,
    **updates: object,
) -> None:
    with pytest.raises(ValueError, match=reason):
        _read(meta, cap, **updates)


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def _integrated(count: int, *, blocks: int = 1) -> dict[str, Any]:
    cap = _cap()
    cap["representation"] = "integrated"
    cap["blocks"] = [
        {
            "block_id": f"b{b}",
            "cooldown": "cd-1",
            "calibration": "cal-2",
            "acquired_ns": b,
            "shots": [
                {"shot_id": f"s{b}-{i}", "prepared": 0, "instrument": None, "values": [0, 0]}
                for i in range(count // blocks + (1 if b < count % blocks else 0))
            ],
        }
        for b in range(blocks)
    ]
    return cap


def test_reference_example_is_normalised_shot_by_shot() -> None:
    """The example's raw waveforms are integrated with the declared weights over the window."""
    capture = _read()
    assert capture.metadata_sha256 == hashlib.sha256(json.dumps(META).encode()).hexdigest()
    assert (capture.clock, capture.calibration, capture.channel) == (
        "lab-clock",
        "cal-2",
        "readout-A",
    )
    assert (capture.protocol, capture.permissions_ref, capture.evidence) == (
        "prepare-measure",
        "synthetic-example",
        "simulated",
    )
    assert (capture.epoch, capture.representation) == ("epoch-1", "raw")
    (block,) = capture.blocks
    assert block == Block("b0", "cd-1", 99, block.shots)
    assert block.shots[0] == Shot("s0", 0, 5.0, -1.0, None)
    assert [shot.instrument for shot in block.shots] == [None, 1, 2]
    assert (block.shots[1].i, block.shots[1].q) == (-3.5, -1.0)


def test_raw_and_integrated_representations_agree() -> None:
    """An integrated capture carrying the filter output equals the raw capture's result."""
    raw = _read().blocks[0].shots[0]
    cap = _cap()
    cap["representation"] = "integrated"
    cap["blocks"][0]["shots"] = [
        {"shot_id": "s0", "prepared": 0, "instrument": None, "values": [5, -1]}
    ]
    assert _read(cap=cap).blocks[0].shots[0] == raw


def test_capture_must_name_the_exact_metadata() -> None:
    """A capture bound to other metadata bytes is refused."""
    _refused("capture uses different acquisition metadata", metadata_sha256="0" * 64)


@pytest.mark.parametrize(
    "changes", [dict(unit="mV"), dict(axes="Q+jI"), dict(convention="mean_z_w")]
)
def test_unit_axes_and_convention_are_fixed(changes: dict[str, object]) -> None:
    """Another unit, axis order or weight convention is refused."""
    _refused("unsupported IQ unit, axes or weight convention", _meta(**changes))


def test_evidence_and_representation_are_closed_sets() -> None:
    """Only simulated or measured evidence and raw or integrated values are read."""
    _refused("unknown evidence or representation", _meta(evidence="estimated"))
    _refused("unknown evidence or representation", representation="filtered")
    assert _read(_meta(evidence="measured")).evidence == "measured"


@pytest.mark.parametrize("window", [[1], [1, 3, 5], "1-3", None])
def test_window_is_one_half_open_pair(window: object) -> None:
    """The integration window is exactly two sample indices."""
    _refused("expected half-open integration window", _meta(window_samples=window))


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        (dict(window_samples=[3, 1]), "integer outside profile range"),
        (dict(window_samples=[1, 1]), "integer outside profile range"),
        (dict(window_samples=[4096, 4097]), "integer outside profile range"),
        (dict(sample_rate_hz=0), "integer outside profile range"),
        (dict(sample_rate_hz=True), "integer outside profile range"),
        (dict(weights=[[1, 0]]), "weights do not match integration window"),
        (dict(weights="unit"), "weights do not match integration window"),
        (dict(weights=[[0, 0], [0, 0]]), "all weights are zero"),
        (dict(calibration=""), "invalid identifier"),
    ],
)
def test_acquisition_metadata_is_refused(changes: dict[str, object], reason: str) -> None:
    """A reversed, empty or out-of-range window, a wrong rate or unusable weights are refused."""
    _refused(reason, _meta(**changes))


def test_one_nonzero_weight_is_enough() -> None:
    """A filter needs one non-zero component, real or imaginary."""
    assert _read(_meta(weights=[[0, 0], [0, 1]])).blocks[0].shots[0].q == pytest.approx(-3.0)
    assert _read(_meta(weights=[[1, 0], [0, 0]])).blocks[0].shots[0].i == pytest.approx(1.0)


def test_waveform_must_cover_the_window_and_stay_bounded() -> None:
    """A waveform ends at or after the window and holds at most 4,096 samples."""
    cap = _cap()
    cap["blocks"][0]["shots"] = [
        {"shot_id": "s0", "prepared": 0, "instrument": None, "values": [[0, 0], [2, 4], [6, 8]]}
    ]
    assert _read(cap=cap).blocks[0].shots[0].i == 5.0
    for values in ([[0, 0], [2, 4]], "samples"):
        cap["blocks"][0]["shots"][0]["values"] = values
        _refused("waveform does not cover integration window or exceeds limit", cap=cap)
    cap["blocks"][0]["shots"][0]["values"] = [[1, 0]] * 4096
    assert _read(cap=cap).blocks[0].shots[0].i == pytest.approx(0.5)
    cap["blocks"][0]["shots"][0]["values"] = [[1, 0]] * 4097
    _refused("waveform does not cover integration window or exceeds limit", cap=cap)


def test_integration_outside_the_supported_range_is_refused() -> None:
    """Finite products whose sum overflows binary64 are refused as an integration error."""
    cap = _cap()
    cap["blocks"][0]["shots"] = [
        {
            "shot_id": "s0",
            "prepared": 0,
            "instrument": None,
            "values": [[0, 0], [1e154, 0], [1e154, 0]],
        }
    ]
    _refused("integration outside supported range", _meta(weights=[[1e154, 0], [1e154, 0]]), cap)


def test_block_count_limit_is_exact() -> None:
    """1 to 256 blocks are read; none, 257 or a non-list is refused."""
    assert len(_read(cap=_integrated(256, blocks=256)).blocks) == 256
    refused: list[dict[str, Any]] = [
        _integrated(257, blocks=257),
        {**_cap(), "blocks": []},
        {**_cap(), "blocks": "all"},
    ]
    for cap in refused:
        _refused("expected 1 to 256 acquisition blocks", cap=cap)


def test_shot_count_limit_is_exact() -> None:
    """16,384 shots across the capture are read; one more is refused."""
    capture = _read(cap=_integrated(16384, blocks=2))
    assert sum(len(block.shots) for block in capture.blocks) == 16384
    _refused("empty block or too many shots", cap=_integrated(16385, blocks=2))


@pytest.mark.parametrize("shots", [[], "none"])
def test_a_block_needs_shots(shots: object) -> None:
    """An empty block or a non-list of shots is refused."""
    cap = _cap()
    cap["blocks"][0]["shots"] = shots
    _refused("empty block or too many shots", cap=cap)


def test_blocks_are_unique_and_share_the_calibration() -> None:
    """A repeated block identifier or a block under another calibration is refused."""
    cap = _cap()
    cap["blocks"] = [
        cap["blocks"][0],
        {**cap["blocks"][0], "shots": [{**cap["blocks"][0]["shots"][0], "shot_id": "t0"}]},
    ]
    _refused("duplicate block or mixed calibration", cap=cap)
    cap = _cap()
    cap["blocks"][0]["calibration"] = "cal-1"
    _refused("duplicate block or mixed calibration", cap=cap)


def test_shots_are_unique_across_blocks() -> None:
    """A shot identifier repeated in the same or another block is refused."""
    cap = _cap()
    cap["blocks"][0]["shots"].append(dict(cap["blocks"][0]["shots"][0]))
    _refused("duplicate shot", cap=cap)
    cap = _cap()
    cap["blocks"].append({**cap["blocks"][0], "block_id": "b1"})
    _refused("duplicate shot", cap=cap)


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("prepared", True, "integer outside profile range"),
        ("prepared", 2, "integer outside profile range"),
        ("instrument", 2, "integer outside profile range"),
        ("instrument", "skip", "integer outside profile range"),
        ("values", [[float("inf"), 0], [2, 4], [6, 8]], "nonfinite number"),
        ("shot_id", "", "invalid identifier"),
    ],
)
def test_shot_fields_are_refused(field: str, value: object, reason: str) -> None:
    """A shot with an out-of-range label, decision or sample is refused."""
    cap = _cap()
    cap["blocks"][0]["shots"][0][field] = value
    _refused(reason, cap=cap)


def test_block_and_shot_objects_are_closed() -> None:
    """An extra field in a block or a shot is refused."""
    cap = _cap()
    cap["blocks"][0]["note"] = "x"
    _refused("expected fields: block_id cooldown calibration acquired_ns shots", cap=cap)
    cap = _cap()
    cap["blocks"][0]["shots"][0]["note"] = "x"
    _refused("expected fields: shot_id prepared instrument values", cap=cap)


def test_entry_point_prints_the_readback_and_refusals(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The entry point prints one readback, and refusals exit 2 with a stated reason."""
    arguments = [str(EX / "metadata.json"), str(EX / "capture.json")]
    code, text = _run(arguments)
    report = json.loads(text)
    assert code == 0
    assert text == json.dumps(report, sort_keys=True) + "\n"
    assert report == {
        "profile": "iq-capture-readback.v1",
        "metadata_sha256": hashlib.sha256((EX / "metadata.json").read_bytes()).hexdigest(),
        "capture_sha256": hashlib.sha256((EX / "capture.json").read_bytes()).hexdigest(),
        "epoch": "epoch-1",
        "channel": "readout-A",
        "evidence": "simulated",
        "representation": "raw",
        "blocks": 1,
        "shots": 3,
    }
    code, text = _run([str(EX / "capture.json"), str(EX / "capture.json")])
    refusal = json.loads(text)
    assert (code, refusal["status"]) == (2, "inadmissible")
    assert refusal["reason"].startswith("expected fields: profile channel calibration")
    code, text = _run([str(tmp_path / "absent.json"), str(EX / "capture.json")])
    assert (code, json.loads(text)) == (
        2,
        {"status": "inadmissible", "reason": "cannot read input"},
    )
    assert main(arguments) == 0
    assert json.loads(capsys.readouterr().out)["shots"] == 3


def test_module_runs_as_a_script() -> None:
    """``python -m scpn_qc_hal.iq_capture`` reads its process arguments and exits with the entry point's code."""
    result = subprocess.run(
        [
            *COVERED,
            "-m",
            "scpn_qc_hal.iq_capture",
            str(EX / "metadata.json"),
            str(EX / "capture.json"),
        ],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["profile"] == "iq-capture-readback.v1"


def _validator() -> Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["$id"] == SCHEMA_ID
    return Draft202012Validator(schema)


def _readback() -> dict[str, Any]:
    report: dict[str, Any] = json.loads(
        _run([str(EX / "metadata.json"), str(EX / "capture.json")])[1]
    )
    return report


def test_packaged_schema_equals_repository_schema() -> None:
    """Keep the packaged schema byte-identical to the repository's schema."""
    packaged = resources.files("scpn_qc_hal").joinpath("schemas/iq_capture_readback.v1.schema.json")
    assert packaged.read_bytes() == SCHEMA_PATH.read_bytes()


def test_every_readback_satisfies_the_schema(tmp_path: Path) -> None:
    """Readbacks of a raw and of a full integrated capture validate."""
    validator = _validator()
    assert list(validator.iter_errors(_readback())) == []
    metadata = tmp_path / "metadata.json"
    metadata.write_text(json.dumps(_meta(evidence="measured")), encoding="utf-8")
    capture = tmp_path / "capture.json"
    full = {
        **_integrated(16384, blocks=256),
        "metadata_sha256": hashlib.sha256(metadata.read_bytes()).hexdigest(),
    }
    capture.write_text(json.dumps(full), encoding="utf-8")
    code, text = _run([str(metadata), str(capture)])
    report = json.loads(text)
    assert (code, report["blocks"], report["shots"], report["evidence"]) == (
        0,
        256,
        16384,
        "measured",
    )
    assert list(validator.iter_errors(report)) == []


@pytest.mark.parametrize(
    "change",
    [
        {"profile": "iq-capture-readback.v2"},
        {"evidence": "estimated"},
        {"representation": "filtered"},
        {"metadata_sha256": "A" * 64},
        {"channel": ""},
        {"blocks": 0},
        {"blocks": 257},
        {"shots": 16385},
        {"extra": 1},
    ],
)
def test_the_schema_refuses_a_changed_readback(change: dict[str, Any]) -> None:
    """A readback with a changed constant, format, bound or field does not satisfy the schema."""
    report = _readback()
    assert list(_validator().iter_errors({**report, **change})) != []
    without = {key: value for key, value in report.items() if key != "shots"}
    assert list(_validator().iter_errors(without)) != []
