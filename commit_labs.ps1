# Коміт усіх лабораторних з моделювання (kpi): покрокова історія для кожної лаби,
# окрема гілка на лабу, push і (за бажання) PR на GitHub.
#
# Запуск з папки kpi у PowerShell НА ІНШОМУ ПК:
#   powershell -ExecutionPolicy Bypass -File .\commit_labs.ps1
#   powershell -ExecutionPolicy Bypass -File .\commit_labs.ps1 -RemoteUrl https://github.com/<логін>/<репо>.git
#   powershell -ExecutionPolicy Bypass -File .\commit_labs.ps1 -RemoteUrl https://github.com/<логін>/<репо>.git -CreatePRs
#
# Без -RemoteUrl скрипт лише створює коміти локально.
# -CreatePRs створює 5 PR через GitHub CLI (gh). Перед цим потрібно виконати: gh auth login
#
# Як це працює: у папці #HISTORY лежать знімки файлів для кожного коміту (manifest.json задає порядок).
# Скрипт по черзі копіює знімок у робочу папку і комітить. У фінальних комітах плейсхолдери
# {{labN-fixK}} у DEFENSE.md / audit.md замінюються на хеші комітів-виправлень.

param(
    [string]$RemoteUrl = "",
    [switch]$CreatePRs
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Invoke-Git {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw "git $($args -join ' ') завершився з помилкою" }
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git не знайдено. Встановіть його з https://git-scm.com"
}
if (-not (git config user.name) -or -not (git config user.email)) {
    Write-Host "Спочатку налаштуйте автора комітів:"
    Write-Host '  git config --global user.name "Дубчак Денис"'
    Write-Host '  git config --global user.email "ваша_пошта@example.com"'
    exit 1
}
if (Test-Path -LiteralPath ".git") {
    throw "У папці вже є .git. Скрипт будує історію з нуля: видаліть папку .git (або візьміть свіжу копію kpi) і запустіть знову."
}
$manifestPath = Join-Path $PSScriptRoot "#HISTORY\manifest.json"
if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "Не знайдено #HISTORY\manifest.json. Скопіюйте папку kpi повністю (разом з #HISTORY)."
}
$manifest = [System.IO.File]::ReadAllText($manifestPath, $Utf8NoBom) | ConvertFrom-Json

Invoke-Git init
Invoke-Git symbolic-ref HEAD refs/heads/main
Invoke-Git config core.quotepath false

$hashes = @{}
$current = "main"
$msgFile = Join-Path $env:TEMP "kpi_commit_msg.txt"

foreach ($st in $manifest) {
    if ($st.branch -ne $current) {
        Invoke-Git checkout -b $st.branch
        $current = $st.branch
    }

    $src = Join-Path $PSScriptRoot ("#HISTORY\" + $st.dir)
    $paths = @()
    foreach ($f in Get-ChildItem -LiteralPath $src -Recurse -File -Force) {
        $rel = $f.FullName.Substring($src.Length + 1)
        $dst = Join-Path $PSScriptRoot $rel
        $dir = Split-Path -Parent $dst
        if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
        if ($f.Extension -eq ".md") {
            $text = [System.IO.File]::ReadAllText($f.FullName, $Utf8NoBom)
            foreach ($k in $hashes.Keys) { $text = $text.Replace("{{" + $k + "}}", $hashes[$k]) }
            [System.IO.File]::WriteAllText($dst, $text, $Utf8NoBom)
        }
        else {
            Copy-Item -LiteralPath $f.FullName -Destination $dst -Force
        }
        $paths += ($rel -replace '\\', '/')
    }

    Invoke-Git add -- @paths
    & git diff --cached --quiet
    if ($LASTEXITCODE -eq 0) { Write-Host "Без змін, пропущено: $($st.message)"; continue }

    [System.IO.File]::WriteAllText($msgFile, $st.message, $Utf8NoBom)
    Invoke-Git commit -q -F $msgFile
    $hashes[$st.key] = (git rev-parse --short HEAD).Trim()
    Write-Host ("[{0}] {1}  {2}" -f $current, $hashes[$st.key], $st.message)
}
Remove-Item -LiteralPath $msgFile -ErrorAction SilentlyContinue

# Перевірка: не залишилось незамінених плейсхолдерів
$left = Get-ChildItem -Path "lab*" -Recurse -Filter *.md | Select-String -Pattern '\{\{lab\d-fix\d\}\}'
if ($left) { Write-Warning "Залишились незамінені плейсхолдери:"; $left | ForEach-Object { Write-Warning $_.ToString() } }

$branches = @($manifest | Where-Object { $_.branch -ne "main" } | ForEach-Object { $_.branch } | Select-Object -Unique)
Write-Host ""
Write-Host "Створено гілки: main, $($branches -join ', ')"

if (-not $RemoteUrl) {
    Write-Host "Коміти створено локально. Для push запустіть з параметром -RemoteUrl (див. GIT_PUSH_COMMANDS.txt)."
    exit 0
}

& git remote get-url origin *> $null
if ($LASTEXITCODE -eq 0) { Invoke-Git remote set-url origin $RemoteUrl } else { Invoke-Git remote add origin $RemoteUrl }
Invoke-Git push -u origin main @branches
Write-Host "Запушено в $RemoteUrl"

if (-not $CreatePRs) {
    Write-Host "PR не створювались. Створіть їх вручну (див. GIT_PUSH_COMMANDS.txt) або запустіть gh-команди звідти."
    exit 0
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw "GitHub CLI (gh) не знайдено: https://cli.github.com" }

$bodyFile = Join-Path $env:TEMP "kpi_pr_body.md"
foreach ($b in $branches) {
    $first = $manifest | Where-Object { $_.branch -eq $b } | Select-Object -First 1
    $body = @"
Здача: **$($first.title)**

Точка входу для рев'ю: ``$($first.lab)/DEFENSE.md``

Історія комітів: spec v1, модель v1, аудит, 3 виправлення через зміну spec (з перегенерацією моделі), ADR, DEFENSE.
Базова гілка — ``$($first.base)``, тому в PR видно лише зміни цієї роботи.
"@
    [System.IO.File]::WriteAllText($bodyFile, $body, $Utf8NoBom)
    & gh pr create --base $first.base --head $b --title $first.title --body-file $bodyFile
    if ($LASTEXITCODE -ne 0) { Write-Warning "Не вдалося створити PR для $b (можливо, вже існує)" }
}
Remove-Item -LiteralPath $bodyFile -ErrorAction SilentlyContinue
Write-Host "Готово. Посилання на PR: gh pr list"
