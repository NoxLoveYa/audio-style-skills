<#
.SYNOPSIS
Installs the audio-style skills for every project.

.EXAMPLE
./install.ps1                                   # check, then copy the skills into ~/.config/opencode/skills
./install.ps1 -Link                             # link each skill to this checkout instead (a git pull updates it)
./install.ps1 -Target ~/.claude/skills          # another skills folder (Claude Code)
./install.ps1 -Check                            # only check the files
./install.ps1 -Uninstall                        # remove the skills of this repo from the target
Add -WhatIf to see the steps without doing them.
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [switch] $Link,
    [switch] $Check,
    [switch] $Uninstall,
    [string] $Target = (Join-Path $HOME ".config/opencode/skills")
)
$ErrorActionPreference = "Stop"
if ($Check -and $Uninstall) { throw "-Check and -Uninstall do not go together. Nothing was changed." }
$Target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Target)
$source = Join-Path $PSScriptRoot "skills"
$entries = @("audio-direction", "music-direction") # the listed skills; every other one stays hidden
$tool = "audio-sources" # holds scripts/audio.py, which any skill may name
$skills = @(Get-ChildItem -LiteralPath $source -Directory)

function Get-Frontmatter([string] $file) {
    # `??` prefers the empty block (`---` straight after `---`), so body text never counts as frontmatter.
    $m = [regex]::Match([IO.File]::ReadAllText($file).Replace("`r`n", "`n"), '(?s)\A---\n(?:(.*?)\n)??---[ \t]*(\n|\z)')
    if ($m.Success) { $m.Groups[1].Value }
}
# True when `audio-style-skills: true` is a direct child of the top-level metadata: mapping. Only the plain frontmatter this
# repo writes counts: one `key: value` per line, quotes closed on the line. Block texts, flow mappings, deeper nesting and
# values that run on are answered with no, so a foreign skill is never taken for ours.
function Test-Marker([string] $head) {
    $value = '(?:"(?:[^"\\]|\\.)*"|''(?:[^'']|'''')*''|[^\s"''\[\]{}|>&*!%@`#?,-][^\n]*)[ ]*'
    $parent = ""; $indent = ""; $found = $false
    foreach ($line in $head -split '\n') {
        if ($line -match "^([\w.-]+):[ ]*$") { $parent = $Matches[1]; $indent = "" }
        elseif ($line -match "^[\w.-]+:[ ]+$value$") { $parent = "" }
        elseif ($parent -and $line -match "^([ ]+)([\w./-]+):[ ]+($value)$") {
            if ($indent -and $indent -ne $Matches[1]) { return $false }
            $indent = $Matches[1]
            if ($parent -ceq "metadata" -and $Matches[2] -ceq "audio-style-skills" -and $Matches[3].Trim() -ceq "true") { $found = $true }
        } else { return $false }
    }
    $found
}
# Real path: links followed, short names expanded. A part that does not exist yet is added back as written.
function Get-RealPath([string] $path) {
    $p = [IO.Path]::GetFullPath($path); $rest = ""
    while (-not (Get-Entry $p)) { $rest = Join-Path (Split-Path $p -Leaf) $rest; $p = Split-Path $p -Parent; if (-not $p) { throw "cannot resolve $path" } }
    if ($env:OS -ne "Windows_NT") { $real = & realpath $p }
    else {
        if (-not ("AudioFs" -as [type])) {
            Add-Type -TypeDefinition @'
using System; using System.IO; using System.Text; using System.Runtime.InteropServices; using Microsoft.Win32.SafeHandles;
public static class AudioFs {
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern SafeFileHandle CreateFile(string n, uint a, uint s, IntPtr p, uint d, uint f, IntPtr t);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern uint GetFinalPathNameByHandle(SafeFileHandle h, StringBuilder b, uint l, uint f);
    public static string Final(string path) {
        using (var h = CreateFile(path, 0, 7, IntPtr.Zero, 3, 0x02000000, IntPtr.Zero)) {
            var b = new StringBuilder(4096);
            if (h.IsInvalid || GetFinalPathNameByHandle(h, b, 4096, 0) == 0) return null;
            var s = b.ToString();
            return s.StartsWith(@"\\?\UNC\") ? @"\\" + s.Substring(8) : s.StartsWith(@"\\?\") ? s.Substring(4) : s;
        }
    }
}
'@
        }
        $real = [AudioFs]::Final($p)
    }
    if (-not $real) { throw "cannot resolve $path (a broken link?): nothing was changed" }
    (Join-Path $real $rest).TrimEnd('\', '/')
}
function Test-Inside([string] $child, [string] $parent) { "$child/".Replace('\', '/').StartsWith("$parent/".Replace('\', '/'), [StringComparison]::OrdinalIgnoreCase) }
function Get-Entry([string] $path) { Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue }
function Test-Link($item) { [bool]($item.Attributes -band [IO.FileAttributes]::ReparsePoint) }
# Ours: a folder (or link target) whose SKILL.md carries the marker, or a dead link to this checkout.
function Test-Ours($item) {
    $file = Join-Path $item.FullName "SKILL.md"
    if (Test-Path -LiteralPath $file) { return Test-Marker (Get-Frontmatter $file) }
    (Test-Link $item) -and ("$(@($item.Target)[0])".TrimEnd('\', '/') -eq (Join-Path $source $item.Name))
}
# A link is removed as a link, so the folder it points to survives.
function Remove-Skill($item) { if (Test-Link $item) { $item.Delete() } else { Remove-Item -LiteralPath $item.FullName -Recurse -Force -Confirm:$false } }

# Installing into this checkout, directly or through a link, would delete the source.
if (-not $Check) {
    $here = Get-RealPath $PSScriptRoot; $there = Get-RealPath $Target
    if ((Test-Inside $there $here) -or ($skills | Where-Object { Test-Inside $here (Join-Path $there $_.Name) })) { throw "$Target overlaps this checkout ($here): choose another target. Nothing was changed." }
}
$installed = @($skills | ForEach-Object { Get-Entry (Join-Path $Target $_.Name) } | Where-Object { $_ })

if ($Uninstall) {
    foreach ($item in $installed) {
        if (-not (Test-Ours $item)) { Write-Warning "kept $($item.FullName): not from this repo"; continue }
        if ($PSCmdlet.ShouldProcess($item.FullName, "remove")) { Remove-Skill $item; "removed $($item.Name)" }
    }
    return
}

# Check: names, frontmatter, sizes, and every file or skill that a text points to.
$problems = @()
$ids = @($skills.Name)
foreach ($dir in $skills) {
    $id = $dir.Name; $file = Join-Path $dir.FullName "SKILL.md"
    if (-not (Test-Path -LiteralPath $file)) { $problems += "${id}: no SKILL.md"; continue }
    $head = Get-Frontmatter $file
    if ($head -notmatch "(?m)^name: $([regex]::Escape($id))$") { $problems += "${id}: name does not match the folder" }
    if ($head -notmatch '(?m)^description: "(?:[^"\\]|\\.)+"$') { $problems += "${id}: description must be one line in double quotes" }
    if (-not (Test-Marker $head)) { $problems += "${id}: missing 'audio-style-skills: true' under metadata" }
    if (($entries -contains $id) -eq ($head -match 'opencode/autoinvoke: false')) { $problems += "${id}: only $($entries -join ' and ') are listed, every other skill has 'opencode/autoinvoke: false'" }
    foreach ($md in Get-ChildItem -LiteralPath $dir.FullName -Recurse -File -Filter *.md) {
        $label = $md.FullName.Substring($source.Length + 1); $limit = if ($md.Name -eq "SKILL.md") { 5120 } else { 8192 }
        if ($md.Length -gt $limit) { $problems += "${label}: over $limit bytes" }
        $text = [IO.File]::ReadAllText($md.FullName)
        foreach ($m in [regex]::Matches($text, '`(?:([a-z0-9-]+)/)?references/([a-z0-9-]+\.md)`')) {
            $owner = if ($m.Groups[1].Success) { $m.Groups[1].Value } else { $id }
            if (-not (Test-Path -LiteralPath (Join-Path $source "$owner/references/$($m.Groups[2].Value)"))) { $problems += "${label}: names $owner/references/$($m.Groups[2].Value), which does not exist" }
        }
        # A script is named alone or inside a command; without a skill in front it is this skill's or the tool's.
        # music-production is another project's skill: naming it, or its scripts, is free.
        foreach ($m in [regex]::Matches($text, '(?<![\w./-])(?:((?:audio|music)-[a-z-]+)/)?scripts/([\w-]+\.py)\b')) {
            if ($m.Groups[1].Value -eq "music-production") { continue }
            $owners = if ($m.Groups[1].Success) { @($m.Groups[1].Value) } else { @($id, $tool) }
            if (-not ($owners | Where-Object { Test-Path -LiteralPath (Join-Path $source "$_/scripts/$($m.Groups[2].Value)") })) { $problems += "${label}: names $($m.Value), which does not exist" }
        }
        foreach ($m in [regex]::Matches($text, '`((?:audio|music)-[a-z-]+)`')) { if (($ids + "music-production") -notcontains $m.Groups[1].Value) { $problems += "${label}: names $($m.Groups[1].Value), which is not a skill" } }
        if ($md.Name -ne "SKILL.md" -and -not [IO.File]::ReadAllText($file).Contains("references/$($md.Name)")) { $problems += "${label}: its SKILL.md never names it" }
    }
}
$texts = @{}
foreach ($id in $entries) {
    $file = Join-Path $source "$id/SKILL.md"
    if (Test-Path -LiteralPath $file) { $texts[$id] = [IO.File]::ReadAllText($file) }
}
if (-not $texts[$entries[0]]) { $problems += "$($entries[0]): the entry skill is missing" }
else {
    foreach ($id in $ids | Where-Object { $entries -notcontains $_ }) {
        if (-not ($texts.Values | Where-Object { $_.Contains("``$id``") })) { $problems += "no entry skill names $id" }
    }
}
if ($texts.Count -eq 2) {
    foreach ($id in $entries) {
        $other = $entries | Where-Object { $_ -ne $id }
        if (-not $texts[$id].Contains("``$other``")) { $problems += "$id does not name $other" }
    }
}
if ($problems) { throw "Check failed:`n  $($problems -join "`n  ")" }
"checked $($skills.Count) skills"
if ($Check) { return }

# Stop before any change when a folder of the same name belongs to someone else.
$foreign = @($installed | Where-Object { -not (Test-Ours $_) } | ForEach-Object FullName)
if ($foreign) { throw "These are not from this repo; move or rename them first, nothing was changed:`n  $($foreign -join "`n  ")" }

if ($PSCmdlet.ShouldProcess($Target, "install $($skills.Count) skills ($(if ($Link) { 'links' } else { 'copies' }))")) {
    [void][IO.Directory]::CreateDirectory($Target)
    foreach ($item in $installed) { Remove-Skill $item }
    foreach ($dir in $skills) {
        $to = Join-Path $Target $dir.Name
        # A junction needs no administrator rights on Windows.
        if ($Link) { [void](New-Item -ItemType $(if ($env:OS -eq "Windows_NT") { "Junction" } else { "SymbolicLink" }) -Path $to -Target $dir.FullName) }
        else { Copy-Item -LiteralPath $dir.FullName -Destination $to -Recurse }
    }
    "installed $($skills.Count) skills into $Target"
}
