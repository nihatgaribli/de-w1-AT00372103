# Prints whoami, date and the student ID, then the output of one step,
# so that every screenshot shows all three as the assignment requires.
# Usage: ./show.ps1 <ID> <step>
#   step: env | data | stream | formats | three | all
param(
    [Parameter(Mandatory = $true)][int]$Id,
    [Parameter(Mandatory = $true)][ValidateSet("env", "data", "stream", "formats", "three", "all")][string]$Step
)
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$py = ".\.venv\Scripts\python.exe"
function Show-Header {
    Write-Host ("-" * 60)
    Write-Host "whoami : $(whoami)"
    Write-Host "date   : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    Write-Host "Ad     : Nihat Garibli (M656a4)"
    Write-Host "ID     : AT00372103 (generator: $Id)"
    Write-Host ("-" * 60)
}
Show-Header
switch ($Step) {
    "env"     { & $py --version; & $py -m pip list | Select-Object -First 10 }
    "data"    { $f = "data\sales_$Id.csv"
                Write-Host "lines: $((Get-Content $f | Measure-Object -Line).Lines)"
                Write-Host ("size : {0:N2} MB" -f ((Get-Item $f).Length / 1MB))
                Get-Content $f -TotalCount 5 }
    "stream"  { & $py src/stream_agg.py $Id }
    "formats" { & $py src/formats.py $Id }
    "three"   { & $py src/three_ways.py $Id }
    "all"     { & $py run_all.py $Id }
}
# Repeat the header so it is visible even when the output scrolls.
Show-Header
