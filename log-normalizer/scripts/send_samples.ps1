# PowerShell script to send all sample logs to the Log Normalizer Service
param(
    [int]$Port = 5044,
    [string]$Host = "127.0.0.1"
)

$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

function Send-Line {
    param([string]$Line)
    $client = New-Object System.Net.Sockets.TcpClient($Host, $Port)
    $stream = $client.GetStream()
    $writer = New-Object System.IO.StreamWriter($stream)
    $writer.WriteLine($Line)
    $writer.Flush()
    $client.Close()
}

Write-Host "Sending syslog samples..."
Get-ChildItem "$Root\samples\syslog\*.log" | Sort-Object Name | ForEach-Object {
    $line = (Get-Content $_.FullName -Raw).Trim()
    Write-Host "  $($_.Name)"
    Send-Line $line
    Start-Sleep -Milliseconds 200
}

Write-Host "Sending JSON samples (minified)..."
Get-ChildItem "$Root\samples\json\*.json" | Sort-Object Name | ForEach-Object {
    $json = Get-Content $_.FullName -Raw | ConvertFrom-Json | ConvertTo-Json -Compress -Depth 20
    Write-Host "  $($_.Name)"
    Send-Line $json
    Start-Sleep -Milliseconds 200
}

Write-Host "Done."
