# Reader CLI UTF-8 output on legacy standard streams

The regression suite invokes the public CLI without UTF-8 flags under strict cp1252 and ASCII with Python UTF-8 mode disabled. It checks Unicode paths, previews, JSON, selected/full content, unchanged hash-only output, UTF-8 diagnostics and in-memory stream compatibility. Temporary fixtures are removed by the tests; only successful unittest timing/detail output is normalized.

> `python -c 'import io, unittest; suite=unittest.defaultTestLoader.discover("/workspace/iterative-prompt/scripts/index/tests", pattern="test_unicode_output.py"); stream=io.StringIO(); result=unittest.TextTestRunner(stream=stream).run(suite); print("legacy-stdio: %s tests passed" % result.testsRun if result.wasSuccessful() else stream.getvalue()); raise SystemExit(0 if result.wasSuccessful() else 1)'`
```
legacy-stdio: 3 tests passed
```
