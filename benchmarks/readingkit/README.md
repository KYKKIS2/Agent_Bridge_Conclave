# ReadingKit coordination rehearsal

A synthetic, standard-library-only task for testing delegation and integration,
not a product dependency or a production telemetry package.

- `spec.md`, `model.py`, `visible_tests.py`, `acceptance_tests.py`, and
  `run_checks.py` were frozen before the original workers ran.
- `advice_tests.py` contains 14 **post-advice** diagnostic methods, not part of
  that original frozen suite.
- `example/` contains the final integrated team output after one narrow repair.
  Its four functional modules match the retained final candidate byte-for-byte;
  only its package initializer has an explanatory comment.

Run the published final example without any accounts, API calls, or packages:

```powershell
python benchmarks/readingkit/check_example.py
```

This runs the same 6 visible, 24 original acceptance, and 14 post-advice methods.
Re-running them is not another live-agent trial or independent evidence.

For a **new** rehearsal, place worker outputs outside the repository, give each
worker explicit owned paths, and keep acceptance tests and prior outputs outside
its permitted inputs. Do not copy the final example to a worker and call that an
independent implementation.

See the [measured outcome](../../docs/testing/coordination-results.md) and
[original plan](../../docs/testing/coordination-campaign.md).
