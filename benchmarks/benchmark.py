"""Synthetic throughput benchmark. Results are measured on the machine running this script."""
import platform
import sys
import time
from src.auditor import audit_batch


def main():
    print(f"Python: {sys.version.split()[0]} | Platform: {platform.platform()}")
    for count in (1_000, 10_000, 100_000):
        calls = [{"call_id": f"bench-{i}", "consent": True,
                  "transcript": "Thanks for calling. How may I help you today?"} for i in range(count)]
        start = time.perf_counter()
        results = audit_batch(calls)
        elapsed = time.perf_counter() - start
        print(f"calls={count} elapsed_seconds={elapsed:.4f} calls_per_second={count / elapsed:.1f} results={len(results)}")

if __name__ == "__main__":
    main()
