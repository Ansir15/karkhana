# SPDX-License-Identifier: Apache-2.0
"""JSON envelopes shared by every pipeline stage."""

from __future__ import annotations

import json
from pathlib import Path

STAGE_ORDER = (
    "synthesize",
    "cut_silence",
    "transcribe",
    "mux_vertical",
    "burn_captions",
)


def stage_envelope(stage: str, stage_input: dict, stage_output: dict, *, ok: bool = True) -> dict:
    if not stage or not str(stage).strip():
        raise ValueError("stage name is required")
    return {
        "stage": stage,
        "ok": bool(ok),
        "input": stage_input,
        "output": stage_output,
    }


def write_json(path: Path, payload: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
