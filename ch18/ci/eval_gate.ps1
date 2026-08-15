$ErrorActionPreference = "Stop"

Write-Host "Running Chapter 18 regression gate..."
python "code\ch18\evaluation\run_regression.py"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Chapter 18 evaluation gate failed."
    exit $LASTEXITCODE
}

Write-Host "Chapter 18 evaluation gate passed."
