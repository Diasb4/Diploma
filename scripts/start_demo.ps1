param(
    [ValidateSet('tfidf','bge-m3')] [string] $Model = 'bge-m3',
    [switch] $Stop
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$frontend = Join-Path $repo 'frontend'
$stateDir = Join-Path $repo 'tmp\mas-live-demo'
$stateFile = Join-Path $stateDir 'processes.json'
$credentialsFile = Join-Path $repo '.env.demo'
$project = 'mas-diploma-demo'

function Stop-OwnedProcesses {
    if (Test-Path -LiteralPath $stateFile) {
        $state = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
        foreach ($entry in $state) {
            $process = Get-Process -Id $entry.id -ErrorAction SilentlyContinue
            if ($null -ne $process -and $process.StartTime.ToUniversalTime().ToString('o') -eq $entry.startedAt) {
                Stop-Process -Id $process.Id
            }
        }
        Remove-Item -LiteralPath $stateFile
    }
}

Push-Location $repo
try {
    if ($Stop) {
        Stop-OwnedProcesses
        if (Test-Path -LiteralPath $credentialsFile) {
            docker compose --project-name $project --env-file $credentialsFile stop database
        }
        Write-Output 'Started demo services stopped; database data is preserved.'
        return
    }

    foreach ($port in @(8000, 3000)) {
        if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
            throw "Port $port is occupied. If this is the MAS demo, open http://127.0.0.1:3000 or use -Stop before restarting."
        }
    }

    if (-not (Test-Path -LiteralPath $credentialsFile)) {
        $databasePassword = [Guid]::NewGuid().ToString('N')
        $demoPassword = [Guid]::NewGuid().ToString('N')
        [IO.File]::WriteAllLines($credentialsFile, @("MAS_POSTGRES_PASSWORD=$databasePassword", "MAS_DEMO_PASSWORD=$demoPassword"))
    }
    $settings = @{}
    foreach ($line in Get-Content -LiteralPath $credentialsFile) {
        if ($line -match '^(MAS_POSTGRES_PASSWORD|MAS_DEMO_PASSWORD)=([a-zA-Z0-9]+)$') { $settings[$Matches[1]] = $Matches[2] }
    }
    if (-not $settings['MAS_POSTGRES_PASSWORD'] -or -not $settings['MAS_DEMO_PASSWORD']) {
        throw 'The local .env.demo file does not contain valid generated demo credentials.'
    }
    $env:MAS_POSTGRES_PASSWORD = $settings['MAS_POSTGRES_PASSWORD']
    $env:MAS_DEMO_PASSWORD = $settings['MAS_DEMO_PASSWORD']
    $env:MAS_DATABASE_URL = "postgresql://mas:$($env:MAS_POSTGRES_PASSWORD)@127.0.0.1:5432/mas"
    $env:MAS_EMBEDDING_MODEL = $Model
    $env:MAS_API_URL = 'http://127.0.0.1:8000'

    docker compose --project-name $project --env-file $credentialsFile up -d --wait database
    if ($LASTEXITCODE -ne 0) { throw 'Could not start the dedicated demo PostgreSQL database.' }
    python -m src.backend.manage init-db
    if ($LASTEXITCODE -ne 0) { throw 'Database initialization failed.' }
    python -m src.backend.manage seed-demo --reuse
    if ($LASTEXITCODE -ne 0) { throw 'Demo seeding failed.' }

    Push-Location $frontend
    try {
        if (-not (Test-Path -LiteralPath 'node_modules/next')) {
            npm.cmd ci --no-audit --no-fund
            if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed.' }
        }
        npm.cmd run build
        if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed.' }
    } finally { Pop-Location }

    New-Item -Path $stateDir -ItemType Directory -Force | Out-Null
    $started = @()
    function Start-DemoServer([string] $Name, [string] $File, [string[]] $Arguments, [string] $Directory, [string] $Url) {
        $process = Start-Process -WindowStyle Hidden -PassThru -FilePath $File -ArgumentList $Arguments `
            -WorkingDirectory $Directory -RedirectStandardOutput (Join-Path $stateDir "$Name.out.log") -RedirectStandardError (Join-Path $stateDir "$Name.err.log")
        $script:started += @{ id = $process.Id; startedAt = $process.StartTime.ToUniversalTime().ToString('o') }
        ConvertTo-Json -InputObject @($script:started) | Set-Content -LiteralPath $stateFile -Encoding UTF8
        for ($attempt = 0; $attempt -lt 60; $attempt++) {
            $process.Refresh()
            if ($process.HasExited) { throw "$Name exited. See the logs in $stateDir." }
            try {
                $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
                if ($response.StatusCode -eq 200) { return }
            } catch { Start-Sleep -Seconds 1 }
        }
        throw "$Name did not respond at $Url. See the logs in $stateDir."
    }
    try {
        Start-DemoServer 'backend' (Get-Command python).Source @('-m','uvicorn','src.backend.main:app','--host','127.0.0.1','--port','8000') $repo 'http://127.0.0.1:8000/openapi.json'
        Start-DemoServer 'frontend' (Get-Command node).Source @('node_modules/next/dist/bin/next','start','--hostname','127.0.0.1','--port','3000') $frontend 'http://127.0.0.1:3000'
    } catch {
        Stop-OwnedProcesses
        throw
    }
    Write-Output 'MAS demo is running at http://127.0.0.1:3000 (API: http://127.0.0.1:8000/docs).'
    Write-Output "Demo usernames: demo-coordinator, demo-student-1, demo-supervisor-1. Password: MAS_DEMO_PASSWORD in $credentialsFile."
} finally { Pop-Location }
