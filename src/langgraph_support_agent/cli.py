from __future__ import annotations

import argparse
import json
from pathlib import Path

from .corpus import DEFAULT_CORPUS_DIR
from .evaluator import load_cases, run_eval
from .graph import run_agent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LangGraph support agent for AI infrastructure repos.")
    parser.add_argument("--corpus-dir", default=str(DEFAULT_CORPUS_DIR))
    subparsers = parser.add_subparsers(dest="command", required=True)

    ask = subparsers.add_parser("ask", help="Ask a support question.")
    ask.add_argument("question")
    ask.add_argument("--json", action="store_true", help="Print the full graph state as JSON.")

    evaluate = subparsers.add_parser("eval", help="Run the support eval set.")
    evaluate.add_argument("--cases", default="evals/support_cases.jsonl")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    corpus_dir = Path(args.corpus_dir)
    if args.command == "ask":
        result = run_agent(args.question, corpus_dir=corpus_dir)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(result["answer"])
        return 1 if result.get("escalate") else 0

    if args.command == "eval":
        report = run_eval(load_cases(args.cases), corpus_dir=corpus_dir)
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] == report["total"] else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())

