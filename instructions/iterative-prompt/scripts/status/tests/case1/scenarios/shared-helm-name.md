# Shared helm naming

Exercise unchanged lifecycle naming and no-Git fallback, explicit-root folder names, root-log fallback and outside-root refusal. The standalone tests exercise the importable API; they do not require the upstream Brick locator's publication metadata.

> `python3 -B -c "import io, unittest; stream=io.StringIO(); suite=unittest.defaultTestLoader.discover('/workspace/iterative-prompt/scripts/status/tests',pattern='test_helm_name.py'); result=unittest.TextTestRunner(stream=stream).run(suite); assert result.wasSuccessful(),stream.getvalue(); print('helm naming tests passed: '+str(result.testsRun))"`
```
helm naming tests passed: 3
```
