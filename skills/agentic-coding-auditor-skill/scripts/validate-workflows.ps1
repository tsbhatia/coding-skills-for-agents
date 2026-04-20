param(
  [string]$WorkflowsPath = ".github/workflows"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -Path $WorkflowsPath)) {
  Write-Error "Workflows path not found: $WorkflowsPath"
  exit 1
}

$files = @(
  Get-ChildItem -Path $WorkflowsPath -File -Filter *.yml
  Get-ChildItem -Path $WorkflowsPath -File -Filter *.yaml
)
if (-not $files) {
  Write-Error "No workflow YAML files found under: $WorkflowsPath"
  exit 1
}

$hasError = $false
$hasYamlParser = $null -ne (Get-Command ConvertFrom-Yaml -ErrorAction SilentlyContinue)

if (-not $hasYamlParser) {
  Write-Host "WARN: ConvertFrom-Yaml not available. Running structural workflow lint checks."
}

foreach ($file in $files) {
  try {
    $raw = Get-Content -Path $file.FullName -Raw
    if ([string]::IsNullOrWhiteSpace($raw)) {
      throw "File is empty."
    }

    if ($hasYamlParser) {
      $doc = ConvertFrom-Yaml -Yaml $raw
      if (-not $doc) {
        throw "Parsed document is empty."
      }
      if (-not $doc.ContainsKey("jobs")) {
        throw "Missing required top-level key: jobs"
      }
      if (-not $doc.ContainsKey("on")) {
        throw "Missing required top-level key: on"
      }

      foreach ($jobName in $doc.jobs.Keys) {
        $job = $doc.jobs[$jobName]
        if (-not $job.ContainsKey("steps")) {
          throw "Job '$jobName' is missing steps."
        }
        if ($job.steps.Count -eq 0) {
          throw "Job '$jobName' has an empty steps array."
        }
      }
    } else {
      if ($raw -match "`t") {
        throw "Tabs detected. YAML requires spaces for indentation."
      }
      if ($raw -notmatch "(?m)^name:\s*.+$") {
        throw "Missing top-level 'name'."
      }
      if ($raw -notmatch "(?m)^on:\s*(\n|\S)") {
        throw "Missing top-level 'on'."
      }
      if ($raw -notmatch "(?m)^jobs:\s*(\n|\S)") {
        throw "Missing top-level 'jobs'."
      }
      if ($raw -notmatch "(?m)^\s{2,}[A-Za-z0-9_-]+:\s*$") {
        throw "No job keys found under jobs."
      }
      if ($raw -notmatch "(?m)^\s{4,}steps:\s*$") {
        throw "No 'steps' blocks found for jobs."
      }
    }

    Write-Host "PASS: $($file.FullName)"
  } catch {
    Write-Host "FAIL: $($file.FullName)"
    Write-Host "  $($_.Exception.Message)"
    $hasError = $true
  }
}

if ($hasError) {
  exit 1
}

Write-Host "All workflow files passed validation."
exit 0
