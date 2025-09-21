#!/bin/bash

# Linux Admin Dashboard - Restart Script
# This script restarts the Flask application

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

print_status "Restarting $APP_NAME..."

# Change to application directory
cd "$APP_DIR" || {
    print_error "Cannot change to application directory: $APP_DIR"
    exit 1
}

# Stop the application
print_status "Stopping $APP_NAME..."
if [ -f "./stop.sh" ]; then
    ./stop.sh
    if [ $? -ne 0 ]; then
        print_warning "Stop script encountered issues, but continuing..."
    fi
else
    print_error "stop.sh not found in $APP_DIR"
    exit 1
fi

# Wait a moment
sleep 2

# Generate new secret key to invalidate sessions
print_status "Invalidating existing sessions..."
python3 -c "
import secrets
import os
os.makedirs('instance', exist_ok=True)
secret_key = secrets.token_hex(32)
with open('instance/secret_key.txt', 'w') as f:
    f.write(secret_key)
print('Sessions invalidated - users will need to login again')
" || {
    print_warning "Failed to invalidate sessions, but continuing..."
}

# Start the application
print_status "Starting $APP_NAME..."
if [ -f "./start.sh" ]; then
    ./start.sh
    if [ $? -eq 0 ]; then
        print_success "$APP_NAME restarted successfully!"
    else
        print_error "Failed to restart $APP_NAME"
        exit 1
    fi
else
    print_error "start.sh not found in $APP_DIR"
    exit 1
fi
