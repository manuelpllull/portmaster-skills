<#
Installs the r36s-port-perf skill for Claude Code, Codex (GPT), OpenCode and Antigravity.

  .\install.ps1                         # user-wide: every agent below
  .\install.ps1 -Agents claude,codex    # only some
  .\install.ps1 -Project E:\projects\nfsu2-recompiled-r36s   # into one repo instead of user-wide
  .\install.ps1 -Uninstall              # remove what this script installs (same -Agents / -Project)

User-wide folders (each gets a copy of skills\r36s-port-perf):
  claude       ~\.claude\skills                 Claude Code (OpenCode reads it too)
  codex        ~\.agents\skills                 Codex user skills (OpenCode reads it too)
  antigravity  ~\.gemini\config\skills          Antigravity 2.0 / IDE (and the legacy ~\.gemini\antigravity\skills)
  opencode     ~\.config\opencode\skills        only needed if you use neither claude nor codex above
Project mode writes <repo>\.claude\skills and <repo>\.agents\skills (Codex, OpenCode and Antigravity
workspaces all read .agents\skills).
Re-run after editing the skill: copies are replaced.
#>
param(
    [string[]]$Agents = @('claude', 'codex', 'antigravity'),
    [string]$Project = '',
    [switch]$Uninstall
)
$ErrorActionPreference = 'Stop'
$name = 'r36s-port-perf'
$src = Join-Path $PSScriptRoot "skills\$name"
if (-not (Test-Path (Join-Path $src 'SKILL.md'))) { throw "SKILL.md not found under $src" }

$targets = @()
if ($Project) {
    if (-not (Test-Path $Project)) { throw "No such folder: $Project" }
    $targets += (Join-Path $Project '.claude\skills')
    $targets += (Join-Path $Project '.agents\skills')
} else {
    $h = $env:USERPROFILE
    foreach ($a in $Agents) {
        switch ($a.ToLower()) {
            'claude'      { $targets += (Join-Path $h '.claude\skills') }
            'codex'       { $targets += (Join-Path $h '.agents\skills') }
            'antigravity' { $targets += (Join-Path $h '.gemini\config\skills'); $targets += (Join-Path $h '.gemini\antigravity\skills') }
            'opencode'    { $targets += (Join-Path $h '.config\opencode\skills') }
            default       { throw "Unknown agent '$a' (claude, codex, antigravity, opencode)" }
        }
    }
}

foreach ($t in $targets) {
    $dest = Join-Path $t $name
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest -Confirm:$false }
    if ($Uninstall) { Write-Output "removed   $dest"; continue }
    New-Item -ItemType Directory -Force $t | Out-Null
    Copy-Item -Recurse $src $dest
    $ws = Join-Path $dest 'evals'
    if (Test-Path $ws) { Remove-Item -Recurse -Force $ws -Confirm:$false }   # test cases stay in the source folder
    Write-Output "installed $dest"
}
if (-not $Uninstall) { Write-Output 'Restart the agent (or start a new session) to load the skill.' }
