# Kokoro TTS Hook for Claude Code - Windows Installation Script
# Requires PowerShell 5.1 or later

#Requires -Version 5.1

$ErrorActionPreference = "Stop"

# Installation paths
$HookDir = "$env:USERPROFILE\.claude\hooks\utils\tts"
$ModelDir = "$env:USERPROFILE\.claude\kokoro-models"
$ScriptName = "kokoro_tts_hook.py"

# Color codes
$ColorInfo = "Cyan"
$ColorSuccess = "Green"
$ColorWarning = "Yellow"
$ColorError = "Red"

function Print-Header {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor $ColorInfo
    Write-Host "  Kokoro TTS Hook - Claude Code Setup" -ForegroundColor $ColorInfo
    Write-Host "========================================" -ForegroundColor $ColorInfo
    Write-Host ""
}

function Print-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor $ColorInfo
}

function Print-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor $ColorSuccess
}

function Print-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor $ColorWarning
}

function Print-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor $ColorError
}

function Check-Python {
    Print-Info "Checking Python installation..."

    $pythonCmd = $null
    foreach ($cmd in @("python", "python3", "py")) {
        try {
            $version = & $cmd --version 2>&1
            if ($LASTEXITCODE -eq 0) {
                $pythonCmd = $cmd
                break
            }
        } catch {
            continue
        }
    }

    if (-not $pythonCmd) {
        Print-Error "Python not found in PATH."
        Print-Info "Please install Python 3.11 or later from: https://www.python.org/downloads/"
        exit 1
    }

    # Check version
    $versionOutput = & $pythonCmd --version 2>&1
    if ($versionOutput -match "Python (\d+)\.(\d+)\.(\d+)") {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]

        if (($major -eq 3 -and $minor -ge 11) -or $major -gt 3) {
            Print-Success "Python $($matches[0]) found"
            return $pythonCmd
        } else {
            Print-Error "Python $($matches[0]) found, but Python 3.11 or later is required."
            Print-Info "Please upgrade Python: https://www.python.org/downloads/"
            exit 1
        }
    } else {
        Print-Warning "Could not determine Python version. Proceeding anyway..."
        return $pythonCmd
    }
}

function Check-UV {
    Print-Info "Checking for uv (PEP 723 runner)..."

    try {
        $uvVersion = & uv --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Print-Success "uv is installed"
            return $true
        }
    } catch {
        # uv not found
    }

    Print-Warning "uv is not installed."
    Write-Host ""
    Write-Host "uv is the recommended tool for running PEP 723 scripts."
    Write-Host "It automatically manages dependencies declared in the script."
    Write-Host ""

    $response = Read-Host "Would you like to install uv now? (y/n)"
    if ($response -match '^[Yy]$') {
        Print-Info "Installing uv..."
        try {
            irm https://astral.sh/uv/install.ps1 | iex

            # Check if it worked
            try {
                $uvVersion = & uv --version 2>&1
                if ($LASTEXITCODE -eq 0) {
                    Print-Success "uv installed successfully!"
                    return $true
                }
            } catch {
                Print-Warning "uv installation completed, but not yet in PATH."
                Print-Info "You may need to restart PowerShell or your terminal."
            }
        } catch {
            Print-Error "Failed to install uv: $_"
            Print-Info "You can install it manually later from: https://docs.astral.sh/uv/"
        }
    } else {
        Print-Warning "Skipping uv installation."
        Print-Info "The script can work with standard Python + pip (dependencies must be pre-installed)"
    }

    return $false
}

function Create-Directories {
    Print-Info "Creating directories..."

    New-Item -ItemType Directory -Force -Path $HookDir | Out-Null
    New-Item -ItemType Directory -Force -Path $ModelDir | Out-Null

    Print-Success "Directories created"
}

function Install-SystemDeps {
    Print-Info "Checking system dependencies (PyAudio for audio playback)..."
    Write-Host ""

    Print-Warning "PyAudio installation on Windows can be challenging."
    Write-Host ""
    Write-Host "PyAudio requires Microsoft C++ Build Tools to compile from source."
    Write-Host "Options:"
    Write-Host "  1. The PEP 723 script will try to install PyAudio automatically on first run"
    Write-Host "  2. You can try: pip install pyaudio"
    Write-Host "  3. If that fails, use a prebuilt wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/"
    Write-Host ""
    Print-Info "Note: The hook will auto-download models and try to install dependencies on first run."
}

function Install-Script {
    Print-Info "Installing hook script..."

    if (-not (Test-Path $ScriptName)) {
        Print-Error "Script file '$ScriptName' not found in current directory!"
        Print-Info "Please run this installer from the kokoro-claude-hook directory."
        exit 1
    }

    Copy-Item -Path $ScriptName -Destination $HookDir -Force

    Print-Success "Hook script installed to $HookDir\$ScriptName"
}

function Test-Installation {
    param([string]$PythonCmd)

    Print-Info "Testing installation..."

    $TestJson = '{"message":"Installation test successful!","title":"Kokoro TTS"}'
    $ScriptPath = Join-Path $HookDir $ScriptName

    try {
        $result = $TestJson | & $PythonCmd $ScriptPath --voice bf_isabella 2>&1
        if ($LASTEXITCODE -eq 0) {
            Print-Success "Installation test passed! TTS should have played."
        } else {
            Print-Warning "Installation test had issues. This may be normal if dependencies aren't installed yet."
            Print-Info "Dependencies will be auto-installed on first use with uv, or you can install manually."
        }
    } catch {
        Print-Warning "Could not run test: $_"
        Print-Info "The hook should still work when called by Claude Code."
    }
}

function Show-Instructions {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor $ColorSuccess
    Write-Host "  Installation Complete!" -ForegroundColor $ColorSuccess
    Write-Host "========================================" -ForegroundColor $ColorSuccess
    Write-Host ""
    Write-Host "Next steps:"
    Write-Host ""
    Write-Host "1. Configure Claude Code to use the hook:"
    Write-Host "   Edit: $env:USERPROFILE\.claude\settings.json"
    Write-Host ""
    Write-Host "   Add this to the 'hooks' array:"
    Write-Host ""
    Write-Host '   {'
    Write-Host '     "type": "notification",'
    Write-Host '     "matcher": "",'
    Write-Host "     `"command`": `"$HookDir\$ScriptName --voice bf_isabella`""
    Write-Host '   }'
    Write-Host ""
    Write-Host "2. Available voice presets:"
    Write-Host "   - bf_isabella (default) - British female, clear and professional"
    Write-Host "   - am_adam - American male, neutral"
    Write-Host "   - gentle_blend - Soft, friendly (blended)"
    Write-Host "   - professional - Authoritative (blended)"
    Write-Host "   - narrator - Storytelling (blended)"
    Write-Host "   - energetic - Upbeat (blended)"
    Write-Host ""
    Write-Host "3. To use a different voice, change the --voice parameter:"
    Write-Host "   `"command`": `"$HookDir\$ScriptName --voice narrator`""
    Write-Host ""
    Write-Host "4. Models will be auto-downloaded on first use (~353 MB total)."
    Write-Host ""
    Print-Success "Enjoy your TTS notifications!"
    Write-Host ""
}

# Main installation flow
function Main {
    Print-Header

    $pythonCmd = Check-Python
    $uvInstalled = Check-UV
    Create-Directories
    Install-SystemDeps
    Install-Script
    Test-Installation -PythonCmd $pythonCmd
    Show-Instructions
}

# Run main function
try {
    Main
} catch {
    Print-Error "Installation failed: $_"
    exit 1
}
