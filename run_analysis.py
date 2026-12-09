"""Run the full study: python run_analysis.py

Requires the environment variable FRED_API_KEY (free key from FRED).
Outputs go to results/ (summary.md, CSV tables, figures).
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from cpi_event_study.pipeline import download_inputs, run  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true",
                        help="ignore cached downloads in data/raw and fetch again")
    parser.add_argument("--out", default="results")
    args = parser.parse_args()

    vintages, levels = download_inputs(use_cache=not args.refresh)
    results = run(vintages, levels, out_dir=args.out)

    print(f"{len(results['panel'])} CPI releases analysed.")
    print(results["reg_main"].round(3).to_string(index=False))
    print(f"\nFull summary written to {args.out}/summary.md")


if __name__ == "__main__":
    main()
