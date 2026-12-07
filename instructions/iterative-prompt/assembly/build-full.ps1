$root = Split-Path -Parent $PSScriptRoot
$assembler = Join-Path $root scripts assemble scripts tool.py
$config = Join-Path $PSScriptRoot config.yaml
$agentDir = Join-Path $root agent
python -B $assembler --config $config --profile agent --format raw --link-base $agentDir --file (Join-Path $agentDir iterative-prompt.agent.md)
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B $assembler --config $config --profile skill --format raw --link-base $root --file (Join-Path $root SKILL.md)
exit $LASTEXITCODE
