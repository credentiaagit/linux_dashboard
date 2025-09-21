#!/bin/bash

# Linux Admin Dashboard - Stop Script
# This script stops the Flask application

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/apps/linux_dashboard"
APP_NAME="Linux Admin Dashboard"

# Function to print colored output
print_status() {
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

# Change to application directory
cd "$APP_DIR" || {
    print_error "Cannot change to application directory: $APP_DIR"
    exit 1
}

# Find and stop Flask processes
print_status "Stopping $APP_NAME..."

# Try to find and kill any running Flask processes
FLASK_PIDS=$(pgrep -f "python3.*app.py" 2>/dev/null)

if [ -z "$FLASK_PIDS" ]; then
    print_warning "No running Flask processes found"
    exit 0
else
    print_status "Found running Flask processes: $FLASK_PIDS"
    
    # Try graceful shutdown first
    echo "$FLASK_PIDS" | xargs kill -TERM
    sleep 2
    
    # Check if processes are still running
    REMAINING_PIDS=$(pgrep -f "python3.*app.py" 2>/dev/null)
    if [ ! -z "$REMAINING_PIDS" ]; then
        print_warning "Force killing remaining processes..."
        echo "$REMAINING_PIDS" | xargs kill -KILL 2>/dev/null
        sleep 1
    fi
    
    # Final check
    FINAL_PIDS=$(pgrep -f "python3.*app.py" 2>/dev/null)
    if [ -z "$FINAL_PIDS" ]; then
        print_success "$APP_NAME stopped successfully"
    else
        print_error "Failed to stop some processes: $FINAL_PIDS"
        exit 1
    fi
fi