param(
    [string]$HostName = "localhost",
    [int]$Port = 5432,
    [string]$Database = "smartlearn",
    [string]$Username = "smart",
    [string]$Password = "smartpass",
    [string]$MigrationDir = ".\db\migration"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command psql -ErrorAction SilentlyContinue)) {
    throw "psql was not found in PATH. Install PostgreSQL client tools or run the SQL files inside the postgres container."
}

$env:PGPASSWORD = $Password

Get-ChildItem -Path $MigrationDir -Filter "V*.sql" |
    Sort-Object Name |
    ForEach-Object {
        Write-Host "Applying migration $($_.Name)..."
        psql `
            --host $HostName `
            --port $Port `
            --username $Username `
            --dbname $Database `
            --set ON_ERROR_STOP=1 `
            --file $_.FullName
    }

Write-Host "Database migrations completed."

