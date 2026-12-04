param(
    [string]$InputFile = "sample_data/conversations.json",
    [string]$OutputFile = "outputs/audit_report.json",
    [switch]$WithLLM
)

$ErrorActionPreference = "Stop"

$arguments = @(
    "-m",
    "src.main",
    "--input",
    $InputFile,
    "--output",
    $OutputFile
)

if ($WithLLM) {
    $arguments += "--with-llm"
}

python @arguments

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}