"""Check published synthetic output offline; no agent or provider is invoked."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root / "example"))
    suite = unittest.TestSuite()
    for name in ("visible", "acceptance", "advice"):
        spec = importlib.util.spec_from_file_location(name + "_cases", root / (name + "_tests.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps({
        "tests": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skips": len(result.skipped),
        "passed": result.wasSuccessful(),
        "scope": "Published final example; not a new independent live-agent run.",
    }))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
