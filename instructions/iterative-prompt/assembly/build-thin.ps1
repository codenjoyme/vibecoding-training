$root = Split-Path -Parent $PSScriptRoot
$assembler = Join-Path $root scripts assemble scripts tool.py
$config = Join-Path $PSScriptRoot config.yaml
python -B $assembler --config $config --profile agent-thin --file (Join-Path $root agent iterative-prompt.agent.md)
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B $assembler --config $config --profile skill-thin --file (Join-Path $root SKILL.md)
exit $LASTEXITCODE
