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

    ticket = subparsers.add_parser("ticket", help="Answer a support ticket from a small JSON payload.")
    ticket.add_argument("ticket_file")
    ticket.add_argument("--json", action="store_true", help="Print the full graph state as JSON.")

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

    if args.command == "ticket":
        ticket_payload = load_ticket(Path(args.ticket_file))
        result = run_agent(format_ticket_question(ticket_payload), corpus_dir=corpus_dir)
        result["ticket"] = {
            key: ticket_payload[key]
            for key in ("id", "source", "title", "priority")
            if key in ticket_payload
        }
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


def load_ticket(path: Path) -> dict[str, object]:
    with path.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError("ticket payload must be a JSON object")
    if "title" not in payload and "body" not in payload:
        raise ValueError("ticket payload needs at least a title or body field")
    return payload


def format_ticket_question(ticket: dict[str, object]) -> str:
    title = str(ticket.get("title", "")).strip()
    body = str(ticket.get("body", "")).strip()
    labels = ticket.get("labels", [])
    if isinstance(labels, list):
        label_text = ", ".join(str(label) for label in labels)
    else:
        label_text = str(labels)

    parts = [
        "Support ticket",
        f"Title: {title}" if title else "",
        f"Labels: {label_text}" if label_text else "",
        f"Body: {body}" if body else "",
    ]
    return "\n".join(part for part in parts if part)


if __name__ == "__main__":
    raise SystemExit(main())
