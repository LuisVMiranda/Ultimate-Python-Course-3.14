$ErrorActionPreference = 'Stop'

$repo = Resolve-Path '.'
$env:UV_CACHE_DIR = Join-Path $repo '.verification-temp\uv-cache'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $repo '.verification-temp\uv-python'

$month = 'notes/05-devops-cloud/month-01-runtime-environments-shells-and-processes'
$outDir = Join-Path $repo ('.verification-temp\month01-devops-fences-' + (Get-Date -Format 'yyyyMMddHHmmss'))
New-Item -ItemType Directory -Force $outDir | Out-Null

$index = 0
$failures = New-Object System.Collections.Generic.List[string]
$pattern = '(?s)```python\s*(.*?)\s*```'

Get-ChildItem $month -Filter '*.md' | Sort-Object Name | ForEach-Object {
  $text = Get-Content $_.FullName -Raw -Encoding UTF8
  $matches = [regex]::Matches($text, $pattern)

  foreach ($match in $matches) {
    $index += 1
    $script = Join-Path $outDir ('fence-{0:00}.py' -f $index)
    Set-Content -Path $script -Value $match.Groups[1].Value -Encoding UTF8

    $result = & uv run --python 3.14 $script 2>&1
    if ($LASTEXITCODE -ne 0) {
      $failures.Add("$($_.Name) fence $index failed:`n$($result -join "`n")")
    }
  }
}

if ($failures.Count) {
  $failures | ForEach-Object { Write-Output $_ }
  exit 1
}

Write-Output "Executed $index Python code fences successfully under uv/Python 3.14."
