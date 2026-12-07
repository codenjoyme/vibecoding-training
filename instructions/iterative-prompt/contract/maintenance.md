## Installation, recovery and verification

The [source agent](../agent/iterative-prompt.agent.md) and [slash prompt](../prompts/iterative-prompt.prompt.md) are registered by [install/config.yaml](../install/config.yaml), which also explicitly places the optional beep seed. Source edits do not update selected IDE agents or injected instructions; reinstall/reload deliberately. Do not widen a scoped feature change to other consumers or installed entries without approval. Historical work records remain provenance, not runtime rules.

Edit the contracts, not the generated entrypoints. Use the [entrypoint build contract](entrypoint-build.md) to switch between full and thin forms.

On cold entry, `begin --init` returns the selected compact runtime profile; do not load it again if the complete text is retained. The full `skill` assembly is for review or authoring, not runtime bootstrap. After mid-UPD compaction, recover only missing required instructions through the mandatory reader without starting another lifecycle. Never treat a summary as the normative text or replay completed requests automatically.

From the course root, run `python -B -m unittest discover -s instructions/iterative-prompt/tests -p test_ide_entrypoints.py` for entrypoint generation and cold IDE/CLI dispatch, and `python -B -m unittest discover -s instructions/iterative-prompt/scripts/lifecycle/tests` for lifecycle behavior. The Docker approval suites and archive adapter require the upstream franchise layout and `cli-test-runner`, which are not bundled with the course. Dynamic status/session fields are normalized only in test adapters, never production. For the exercise, use the [Module 058 walkthrough](../../../modules/058-workspace-kickoff-iterative-prompt/walkthrough.md).
