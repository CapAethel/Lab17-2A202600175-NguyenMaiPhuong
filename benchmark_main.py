"""Benchmark entry point - Run the full benchmark suite."""
import logging
import sys
from benchmark.runner import BenchmarkRunner
from benchmark.report import generate_report, print_summary

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    """Run the benchmark comparing memory vs no-memory agents."""
    print("=" * 60)
    print("  Multi-Memory Agent Benchmark")
    print("  10 Multi-Turn Conversations")
    print("  Memory Agent vs No-Memory Baseline")
    print("=" * 60)

    runner = BenchmarkRunner()

    try:
        results = runner.run_all()
    except Exception as e:
        print(f"\n[FAIL] Benchmark failed: {e}")
        logger.exception("Benchmark error")
        sys.exit(1)

    # Generate summary
    summary = runner.get_summary()
    print_summary(summary)

    # Generate report
    report_path = generate_report(results, summary)
    print(f"\n[OK] Benchmark complete! Report: {report_path}")


if __name__ == "__main__":
    main()
