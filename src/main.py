"""Command-line entry point for YubiSafe."""
import argparse
import json
import sys
from pathlib import Path
from .auditor import audit_batch
from .report_generator import build_report


def main() -> int:
    parser = argparse.ArgumentParser(description="YubiSafe voice-agent safety auditor")
    parser.add_argument("--input", required=True, help="JSON file containing a top-level calls array")
    parser.add_argument("--output", default="audit_report.json", help="Output report path")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or "calls" not in payload:
            raise ValueError("Input must be an object containing a 'calls' array")
        results = audit_batch(payload["calls"], args.workers)
        report = build_report(results)
        Path(args.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report["summary"], indent=2))
        print(f"Report written to {args.output}")
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
