$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$keyFile = Join-Path $PSScriptRoot 'id_ed25519'
$knownHosts = Join-Path $PSScriptRoot 'known_hosts'

if (-not (Test-Path -LiteralPath $keyFile -PathType Leaf)) {
    throw "SSH private key not found: $keyFile"
}

if (-not (Test-Path -LiteralPath $knownHosts -PathType Leaf)) {
    throw "SSH known_hosts file not found: $knownHosts"
}

$previousGitAskPass = $env:GIT_ASKPASS
$previousSshAskPass = $env:SSH_ASKPASS
$previousSshAskPassRequire = $env:SSH_ASKPASS_REQUIRE
$previousGitSshCommand = $env:GIT_SSH_COMMAND

try {
    $env:GIT_ASKPASS = ''
    $env:SSH_ASKPASS = ''
    $env:SSH_ASKPASS_REQUIRE = 'never'
    $env:GIT_SSH_COMMAND = 'ssh -o IdentityFile=none -o IdentityFile="{0}" -o IdentitiesOnly=yes -o IdentityAgent=none -o UserKnownHostsFile="{1}" -o StrictHostKeyChecking=yes' -f $keyFile, $knownHosts

    & git -C $repoRoot push origin HEAD
    exit $LASTEXITCODE
}
finally {
    $env:GIT_ASKPASS = $previousGitAskPass
    $env:SSH_ASKPASS = $previousSshAskPass
    $env:SSH_ASKPASS_REQUIRE = $previousSshAskPassRequire
    $env:GIT_SSH_COMMAND = $previousGitSshCommand
}
