from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .graph import run_agent


@dataclass(frozen=True)
class EvalCase:
    id: str
    question: str
    must_include: list[str]
    intent: str


def load_cases(path: str | Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        cases.append(
            EvalCase(
                id=str(raw["id"]),
                question=str(raw["question"]),
                must_include=[str(item) for item in raw.get("must_include", [])],
                intent=str(raw.get("intent", "")),
            )
        )
    return cases


def run_eval(cases: Iterable[EvalCase], *, corpus_dir: str | Path) -> dict[str, object]:
    rows = []
    passed = 0
    total = 0
    for case in cases:
        total += 1
        result = run_agent(case.question, corpus_dir=corpus_dir)
        answer = result.get("answer", "")
        lower_answer = answer.lower()
        missing = [term for term in case.must_include if term.lower() not in lower_answer]
        ok = not missing and result.get("intent") == case.intent and not result.get("escalate", False)
        passed += int(ok)
        rows.append(
            {
                "id": case.id,
                "ok": ok,
                "intent": result.get("intent"),
                "missing": missing,
                "confidence": result.get("confidence", 0.0),
                "escalate": result.get("escalate", False),
            }
        )
    return {"total": total, "passed": passed, "pass_rate": passed / total if total else 0.0, "rows": rows}

