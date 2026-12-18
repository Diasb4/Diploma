# Run after installing Python, Node.js and Playwright dependencies.
param([ValidateSet('tfidf','bge-m3')] [string] $Model = 'bge-m3')
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$frontend = Join-Path $repo 'frontend'
$evidence = Join-Path $repo ('tmp\demo-verification-' + [Guid]::NewGuid().ToString('N'))
New-Item -Path $evidence -ItemType Directory | Out-Null

foreach ($port in @(8000, 3000)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        throw "Port $port is already occupied. Stop the corresponding development server before running the isolated demo test."
    }
}

$container = 'mas-demo-test-' + [Guid]::NewGuid().ToString('N')
$backendProcess = $null
$frontendProcess = $null
$containerStarted = $false

function Wait-Http([string] $Url, $Process) {
    for ($attempt = 0; $attempt -lt 45; $attempt++) {
        $Process.Refresh()
        if ($Process.HasExited) { throw "Server exited while waiting for $Url. See $evidence." }
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
            if ($response.StatusCode -eq 200) { return }
        } catch { Start-Sleep -Seconds 1 }
    }
    throw "Server did not respond at $Url. See $evidence."
}

try {
    $env:POSTGRES_PASSWORD = [Guid]::NewGuid().ToString('N')
    $env:MAS_DEMO_PASSWORD = [Guid]::NewGuid().ToString('N')
    docker run --rm -d --name $container -e POSTGRES_PASSWORD -e POSTGRES_USER=mas -e POSTGRES_DB=mas -p 127.0.0.1::5432 postgres:16
    if ($LASTEXITCODE -ne 0) { throw 'Could not start PostgreSQL.' }
    $containerStarted = $true
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        docker exec $container pg_isready -U mas -d mas
        if ($LASTEXITCODE -eq 0) { break }
        Start-Sleep -Seconds 2
    }
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL did not become ready.' }
    $databasePort = (docker port $container 5432/tcp | Select-Object -First 1).Split(':')[-1].Trim()
    $env:MAS_DATABASE_URL = "postgresql://mas:$($env:POSTGRES_PASSWORD)@127.0.0.1:$databasePort/mas"
    $env:MAS_TEST_DATABASE_URL = $env:MAS_DATABASE_URL
    $env:MAS_BROWSER_URL = 'http://127.0.0.1:3000'
    $env:MAS_BROWSER_EVIDENCE_DIR = $evidence
    $env:MAS_API_URL = 'http://127.0.0.1:8000'
    $env:MAS_EMBEDDING_MODEL = $Model
    $env:MAS_BROWSER_MODEL = $Model

    Push-Location $repo
    try {
        python -m src.backend.manage init-db
        if ($LASTEXITCODE -ne 0) { throw 'Database initialization failed.' }
        python -m src.backend.manage seed-demo
        if ($LASTEXITCODE -ne 0) { throw 'Demo seeding failed.' }
    } finally { Pop-Location }

    Push-Location $frontend
    try {
        npm.cmd run build
        if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed.' }
    } finally { Pop-Location }

    $backendProcess = Start-Process -WindowStyle Hidden -PassThru -FilePath (Get-Command python).Source `
        -ArgumentList '-m', 'uvicorn', 'src.backend.main:app', '--host', '127.0.0.1', '--port', '8000' `
        -WorkingDirectory $repo -RedirectStandardOutput (Join-Path $evidence 'backend.out.log') -RedirectStandardError (Join-Path $evidence 'backend.err.log')
    Wait-Http 'http://127.0.0.1:8000/openapi.json' $backendProcess

    $frontendProcess = Start-Process -WindowStyle Hidden -PassThru -FilePath (Get-Command node).Source `
        -ArgumentList 'node_modules/next/dist/bin/next', 'start', '--hostname', '127.0.0.1', '--port', '3000' `
        -WorkingDirectory $frontend -RedirectStandardOutput (Join-Path $evidence 'frontend.out.log') -RedirectStandardError (Join-Path $evidence 'frontend.err.log')
    Wait-Http 'http://127.0.0.1:3000' $frontendProcess

    Push-Location $repo
    try {
        # Unit/in-process integration fixtures remain fast and deterministic; the live API uses the selected model.
        $env:MAS_EMBEDDING_MODEL = 'tfidf'
        python -m pytest tests -q -p no:cacheprovider
        if ($LASTEXITCODE -ne 0) { throw "Demo verification failed. See $evidence." }
    } finally { Pop-Location }
    Write-Output "Demo verification evidence: $evidence"
} finally {
    foreach ($process in @($frontendProcess, $backendProcess)) {
        if ($null -ne $process) {
            $process.Refresh()
            if (-not $process.HasExited) { Stop-Process -Id $process.Id }
        }
    }
    if ($containerStarted) { docker stop $container | Out-Null }
}
