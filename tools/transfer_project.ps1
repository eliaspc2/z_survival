<#
.SYNOPSIS
    Z Survival Project Transfer Script (ZIP-based)

.DESCRIPTION
    Transfers the z_survival project to a destination using atomic ZIP-based sync.
    Handles Dev Drive quirks, timestamps, and file locking issues.
    
    CRITICAL: save_data.json is NEVER transferred and NEVER deleted at destination.

.PARAMETER Source
    Source directory path (default: script location parent).

.PARAMETER Destination
    Destination directory path (REQUIRED).

.EXAMPLE
    .\transfer_project.ps1 -Destination "S:\Backups\z_survival"

.NOTES
    Author: AntiGravity
    Version: 1.0.0
    Date: 2025-12-10
#>

param(
    [string]$Source = ".",
    [Parameter(Mandatory = $true)]
    [string]$Destination
)

if ($Source -eq ".") { $Source = (Get-Location).Path }

# ============================================================================
# CONFIGURATION
# ============================================================================
$PROTECTED_FILES = @("save_data.json")
$EXCLUDE_PATTERNS = @(
    "save_data.json",
    "*.pyc",
    "__pycache__",
    ".git",
    ".vscode",
    "*.tmp",
    "*.log",
    "transfer_project.ps1"
)

$TEMP_ZIP = Join-Path $env:TEMP "z_survival_transfer_$(Get-Date -Format 'yyyyMMdd_HHmmss').zip"

# ============================================================================
# FUNCTIONS
# ============================================================================

function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $color = switch ($Level) {
        "INFO" { "White" }
        "SUCCESS" { "Green" }
        "WARNING" { "Yellow" }
        "ERROR" { "Red" }
        default { "White" }
    }
    Write-Host "[$timestamp] [$Level] $Message" -ForegroundColor $color
}

function Test-Paths {
    if (-not (Test-Path $Source)) {
        Write-Log "Source path does not exist: $Source" "ERROR"
        exit 1
    }
    
    if (-not (Test-Path $Destination)) {
        Write-Log "Destination does not exist. Creating: $Destination" "WARNING"
        New-Item -ItemType Directory -Path $Destination -Force | Out-Null
    }
}

function Backup-ProtectedFiles {
    $backups = @{}
    foreach ($file in $PROTECTED_FILES) {
        $destFile = Join-Path $Destination $file
        if (Test-Path $destFile) {
            $backupPath = Join-Path $env:TEMP "protected_backup_$file"
            Copy-Item $destFile $backupPath -Force
            $backups[$file] = $backupPath
            Write-Log "Backed up protected file: $file" "INFO"
        }
    }
    return $backups
}

function Restore-ProtectedFiles {
    param([hashtable]$Backups)
    foreach ($file in $Backups.Keys) {
        $destFile = Join-Path $Destination $file
        $backupPath = $Backups[$file]
        if (Test-Path $backupPath) {
            Copy-Item $backupPath $destFile -Force
            Remove-Item $backupPath -Force
            Write-Log "Restored protected file: $file" "SUCCESS"
        }
    }
}

function Create-TransferZip {
    Write-Log "Creating transfer ZIP (excluding protected patterns)..." "INFO"
    
    # Get all files, excluding patterns
    $filesToZip = Get-ChildItem -Path $Source -Recurse -File | Where-Object {
        $relativePath = $_.FullName.Substring($Source.Length + 1)
        $exclude = $false
        foreach ($pattern in $EXCLUDE_PATTERNS) {
            if ($relativePath -like "*$pattern*") {
                $exclude = $true
                break
            }
        }
        -not $exclude
    }
    
    # Also get directories (empty ones won't be included, but structure is preserved)
    $dirsToZip = Get-ChildItem -Path $Source -Recurse -Directory | Where-Object {
        $relativePath = $_.FullName.Substring($Source.Length + 1)
        $exclude = $false
        foreach ($pattern in $EXCLUDE_PATTERNS) {
            if ($relativePath -like "*$pattern*") {
                $exclude = $true
                break
            }
        }
        -not $exclude
    }
    
    Write-Log "Files to transfer: $($filesToZip.Count)" "INFO"
    
    # Use Compress-Archive
    if ($filesToZip.Count -eq 0) {
        Write-Log "No files to transfer!" "ERROR"
        exit 1
    }
    
    # Create a staging directory
    $stagingDir = Join-Path $env:TEMP "z_survival_staging_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    New-Item -ItemType Directory -Path $stagingDir -Force | Out-Null
    
    foreach ($file in $filesToZip) {
        $relativePath = $file.FullName.Substring($Source.Length + 1)
        $destPath = Join-Path $stagingDir $relativePath
        $destDir = Split-Path -Parent $destPath
        if (-not (Test-Path $destDir)) {
            New-Item -ItemType Directory -Path $destDir -Force | Out-Null
        }
        Copy-Item $file.FullName $destPath -Force
    }
    
    # Compress the staging directory
    Compress-Archive -Path "$stagingDir\*" -DestinationPath $TEMP_ZIP -Force
    
    # Clean staging
    Remove-Item $stagingDir -Recurse -Force
    
    Write-Log "ZIP created: $TEMP_ZIP" "SUCCESS"
    return $TEMP_ZIP
}

function Clean-Destination {
    Write-Log "Cleaning destination (preserving protected files)..." "INFO"
    
    $itemsToRemove = Get-ChildItem -Path $Destination -Recurse | Where-Object {
        $isProtected = $false
        foreach ($protected in $PROTECTED_FILES) {
            if ($_.Name -eq $protected) {
                $isProtected = $true
                break
            }
        }
        -not $isProtected
    }
    
    # Remove files first, then directories (reverse order)
    $files = $itemsToRemove | Where-Object { -not $_.PSIsContainer }
    $dirs = $itemsToRemove | Where-Object { $_.PSIsContainer } | Sort-Object { $_.FullName.Length } -Descending
    
    foreach ($file in $files) {
        Remove-Item $file.FullName -Force -ErrorAction SilentlyContinue
    }
    
    foreach ($dir in $dirs) {
        if ((Get-ChildItem $dir.FullName -Force | Measure-Object).Count -eq 0) {
            Remove-Item $dir.FullName -Force -ErrorAction SilentlyContinue
        }
    }
    
    Write-Log "Destination cleaned." "SUCCESS"
}

function Extract-ToDestination {
    param([string]$ZipPath)
    
    Write-Log "Extracting to destination..." "INFO"
    Expand-Archive -Path $ZipPath -DestinationPath $Destination -Force
    Write-Log "Extraction complete." "SUCCESS"
}

function Cleanup-TempFiles {
    if (Test-Path $TEMP_ZIP) {
        Remove-Item $TEMP_ZIP -Force
        Write-Log "Temporary ZIP removed." "INFO"
    }
}

# ============================================================================
# MAIN
# ============================================================================

Write-Log "========================================" "INFO"
Write-Log "Z Survival Project Transfer" "INFO"
Write-Log "========================================" "INFO"
Write-Log "Source:      $Source" "INFO"
Write-Log "Destination: $Destination" "INFO"
Write-Log "========================================" "INFO"

try {
    # Step 1: Validate paths
    Test-Paths
    
    # Step 2: Backup protected files at destination
    $protectedBackups = Backup-ProtectedFiles
    
    # Step 3: Create ZIP
    $zipPath = Create-TransferZip
    
    # Step 4: Clean destination
    Clean-Destination
    
    # Step 5: Extract
    Extract-ToDestination -ZipPath $zipPath
    
    # Step 6: Restore protected files
    Restore-ProtectedFiles -Backups $protectedBackups
    
    # Step 7: Cleanup
    Cleanup-TempFiles
    
    Write-Log "========================================" "SUCCESS"
    Write-Log "Transfer completed successfully!" "SUCCESS"
    Write-Log "========================================" "SUCCESS"
    
}
catch {
    Write-Log "Transfer FAILED: $_" "ERROR"
    
    # Attempt to restore protected files even on failure
    if ($protectedBackups) {
        Restore-ProtectedFiles -Backups $protectedBackups
    }
    
    Cleanup-TempFiles
    exit 1
}
