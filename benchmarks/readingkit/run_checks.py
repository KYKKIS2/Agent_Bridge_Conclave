"""Run frozen visible/acceptance cases against one isolated candidate."""

import argparse
import importlib.util
import json
import sys
import unittest
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--suite", choices=("visible", "acceptance"), default="visible")
    parser.add_argument("--case-class", help="Optional visible class for a component worker.")
    args = parser.parse_args()
    sys.path.insert(0, str(args.candidate.resolve()))
    source = Path(__file__).resolve().parent / f"{args.suite}_tests.py"
    spec = importlib.util.spec_from_file_location("frozen_readingkit_cases", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    suite = (
        unittest.defaultTestLoader.loadTestsFromTestCase(getattr(module, args.case_class))
        if args.case_class else unittest.defaultTestLoader.loadTestsFromModule(module)
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps({
        "suite": args.suite,
        "tests": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skips": len(result.skipped),
        "passed": result.wasSuccessful(),
    }))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
