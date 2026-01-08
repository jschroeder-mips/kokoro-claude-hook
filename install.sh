#!/bin/bash

# Kokoro TTS Hook for Claude Code - Installation Script
# Supports MacOS and Linux

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Installation paths
HOOK_DIR="$HOME/.claude/hooks/utils/tts"
MODEL_DIR="$HOME/.claude/kokoro-models"
SCRIPT_NAME="kokoro_tts_hook.py"

# Print colored message
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  Kokoro TTS Hook - Claude Code Setup${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Get Linux distribution
get_linux_distro() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        echo "$ID"
    else
        echo "unknown"
    fi
}

# Check Python version
check_python() {
    print_info "Checking Python installation..."

    if ! command_exists python3; then
        print_error "Python 3 not found. Please install Python 3.11 or later."
        exit 1
    fi

    PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    REQUIRED_VERSION="3.11"

    # Compare versions
    if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
        print_error "Python $PYTHON_VERSION found, but Python $REQUIRED_VERSION or later is required."
        print_info "Please upgrade Python: https://www.python.org/downloads/"
        exit 1
    fi

    print_success "Python $PYTHON_VERSION found"
}

# Check and offer to install uv
check_uv() {
    print_info "Checking for uv (PEP 723 runner)..."

    if command_exists uv; then
        print_success "uv is installed"
        return 0
    fi

    print_warning "uv is not installed."
    echo ""
    echo "uv is the recommended tool for running PEP 723 scripts."
    echo "It automatically manages dependencies declared in the script."
    echo ""
    read -p "Would you like to install uv now? (y/n): " -n 1 -r
    echo ""

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Installing uv..."
        curl -LsSf https://astral.sh/uv/install.sh | sh

        # Source the shell config to get uv in PATH
        if [ -f "$HOME/.cargo/env" ]; then
            . "$HOME/.cargo/env"
        fi

        if command_exists uv; then
            print_success "uv installed successfully!"
        else
            print_warning "uv installation may have succeeded, but it's not in PATH yet."
            print_info "You may need to restart your terminal or run: source ~/.cargo/env"
        fi
    else
        print_warning "Skipping uv installation."
        print_info "You can install it later with: curl -LsSf https://astral.sh/uv/install.sh | sh"
        print_info "Or the script can work with standard Python + pip (dependencies must be pre-installed)"
    fi
}

# Create directories
create_directories() {
    print_info "Creating directories..."

    mkdir -p "$HOOK_DIR"
    mkdir -p "$MODEL_DIR"

    print_success "Directories created"
}

# Install system dependencies
install_system_deps() {
    print_info "Checking system dependencies (PortAudio for audio playback)..."

    # Detect OS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # MacOS
        if command_exists brew; then
            print_info "Installing PortAudio via Homebrew..."
            if brew list portaudio &>/dev/null; then
                print_success "PortAudio already installed"
            else
                brew install portaudio
                print_success "PortAudio installed"
            fi
        else
            print_warning "Homebrew not found. Please install PortAudio manually:"
            print_info "  1. Install Homebrew: https://brew.sh"
            print_info "  2. Run: brew install portaudio"
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        DISTRO=$(get_linux_distro)

        case "$DISTRO" in
            ubuntu|debian)
                print_info "Detected Debian/Ubuntu. Installing PortAudio..."
                sudo apt-get update
                sudo apt-get install -y portaudio19-dev python3-dev
                print_success "PortAudio installed"
                ;;
            fedora|rhel|centos)
                print_info "Detected Fedora/RHEL/CentOS. Installing PortAudio..."
                sudo yum install -y portaudio-devel python3-devel
                print_success "PortAudio installed"
                ;;
            arch)
                print_info "Detected Arch Linux. Installing PortAudio..."
                sudo pacman -S --noconfirm portaudio python
                print_success "PortAudio installed"
                ;;
            *)
                print_warning "Unknown Linux distribution: $DISTRO"
                print_info "Please install PortAudio manually for your distribution."
                print_info "Package name is usually: portaudio19-dev or portaudio-devel"
                ;;
        esac
    else
        print_warning "Unknown OS: $OSTYPE"
        print_info "Please ensure PortAudio is installed for PyAudio to work."
    fi
}

# Copy script
install_script() {
    print_info "Installing hook script..."

    if [ ! -f "$SCRIPT_NAME" ]; then
        print_error "Script file '$SCRIPT_NAME' not found in current directory!"
        print_info "Please run this installer from the kokoro-claude-hook directory."
        exit 1
    fi

    cp "$SCRIPT_NAME" "$HOOK_DIR/"
    chmod +x "$HOOK_DIR/$SCRIPT_NAME"

    print_success "Hook script installed to $HOOK_DIR/$SCRIPT_NAME"
}

# Test installation
test_installation() {
    print_info "Testing installation..."

    TEST_JSON='{"message":"Installation test successful!","title":"Kokoro TTS"}'

    if echo "$TEST_JSON" | "$HOOK_DIR/$SCRIPT_NAME" --voice bf_isabella 2>/dev/null; then
        print_success "Installation test passed! TTS should have played."
    else
        print_warning "Installation test had issues. This may be normal if audio isn't available."
        print_info "The hook will still work when called by Claude Code."
    fi
}

# Show post-install instructions
show_instructions() {
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  Installation Complete!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Next steps:"
    echo ""
    echo "1. Configure Claude Code to use the hook:"
    echo "   Edit: ~/.claude/settings.json"
    echo ""
    echo "   Add this to the 'hooks' array:"
    echo ""
    echo '   {'
    echo '     "type": "notification",'
    echo '     "matcher": "",'
    echo "     \"command\": \"$HOOK_DIR/$SCRIPT_NAME --voice bf_isabella\""
    echo '   }'
    echo ""
    echo "2. Available voice presets:"
    echo "   - bf_isabella (default) - British female, clear and professional"
    echo "   - am_adam - American male, neutral"
    echo "   - gentle_blend - Soft, friendly (blended)"
    echo "   - professional - Authoritative (blended)"
    echo "   - narrator - Storytelling (blended)"
    echo "   - energetic - Upbeat (blended)"
    echo ""
    echo "3. To use a different voice, change the --voice parameter:"
    echo "   \"command\": \"$HOOK_DIR/$SCRIPT_NAME --voice narrator\""
    echo ""
    echo "4. See examples/ directory for advanced configurations"
    echo ""
    echo "Models will be auto-downloaded on first use (~353 MB total)."
    echo ""
    print_success "Enjoy your TTS notifications!"
    echo ""
}

# Main installation flow
main() {
    print_header

    check_python
    check_uv
    create_directories
    install_system_deps
    install_script
    test_installation
    show_instructions
}

# Run main function
main
