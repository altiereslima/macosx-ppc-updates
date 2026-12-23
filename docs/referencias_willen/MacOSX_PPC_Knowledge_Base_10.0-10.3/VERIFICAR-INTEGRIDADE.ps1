# Execute na pasta raiz extraída da base de conhecimento.
$ErrorActionPreference = 'Stop'
$manifest = Join-Path (Get-Location) 'CHECKSUMS.sha256'
if (-not (Test-Path -LiteralPath $manifest)) {
    throw 'CHECKSUMS.sha256 não encontrado. Execute este script na pasta raiz do pacote.'
}
$failures = @()
Get-Content -LiteralPath $manifest | ForEach-Object {
    if ($_ -match '^([0-9a-fA-F]{64})\s+\*?(.+)$') {
        $expected = $Matches[1].ToLowerInvariant()
        $relative = $Matches[2].Trim()
        if (-not (Test-Path -LiteralPath $relative -PathType Leaf)) {
            $failures += "AUSENTE: $relative"
        } else {
            $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $relative).Hash.ToLowerInvariant()
            if ($actual -ne $expected) { $failures += "HASH DIVERGENTE: $relative" }
            else { Write-Host "OK: $relative" }
        }
    }
}
if ($failures.Count -gt 0) {
    $failures | ForEach-Object { Write-Error $_ }
    exit 1
}
Write-Host 'Integridade verificada: todos os arquivos listados correspondem aos hashes SHA-256.'
