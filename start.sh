#!/bin/bash

# Linux Admin Dashboard - Start Script
# This script starts the Flask application

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/apps/linux_dashboard"
APP_NAME="Linux Admin Dashboard"
FLASK_APP="app.py"
PID_FILE="$APP_DIR/app.pid"
LOG_FILE="$APP_DIR/app.log"
PORT=5000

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

# Check if running as root
if [[ $EUID -eq 0 ]]; then
    print_warning "Running as root. Consider using a non-root user for security."
fi

# Change to application directory
cd "$APP_DIR" || {
    print_error "Cannot change to application directory: $APP_DIR"
    exit 1
}

# Check if application is already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        print_warning "$APP_NAME is already running (PID: $PID)"
        print_status "Use './stop.sh' to stop it first, or './restart.sh' to restart"
        exit 1
    else
        print_warning "Stale PID file found. Removing it."
        rm -f "$PID_FILE"
    fi
fi

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    print_error "Python3 is not installed or not in PATH"
    exit 1
fi

# Check if required packages are installed
print_status "Checking dependencies..."
if ! python3 -c "import flask, flask_sqlalchemy, flask_login, paramiko" 2>/dev/null; then
    print_error "Required Python packages are missing"
    print_status "Installing dependencies from requirements.txt..."
    if [ -f "requirements.txt" ]; then
        pip3 install -r requirements.txt || {
            print_error "Failed to install dependencies"
            exit 1
        }
    else
        print_error "requirements.txt not found"
        exit 1
    fi
fi

# Create instance directory if it doesn't exist
mkdir -p instance

# Generate new secret key to invalidate existing sessions
print_status "Generating new secret key to invalidate existing sessions..."
PYTHONPATH=$APP_DIR python3 -c "
import secrets
import os
secret_key = secrets.token_hex(32)
with open('instance/secret_key.txt', 'w') as f:
    f.write(secret_key)
print('New secret key generated - all existing sessions invalidated')
" || {
    print_error "Failed to generate secret key"
    exit 1
}

# Check if database exists, create if not
DB_PATH="instance/admin_dashboard.db"
if [ ! -f "$DB_PATH" ]; then
    print_status "Database not found. Creating database..."
    PYTHONPATH=$APP_DIR python3 -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('Database created successfully')
" || {
        print_error "Failed to create database"
        exit 1
    }
else
    print_status "Database found at: $DB_PATH"
fi

# Start the application
print_status "Starting $APP_NAME..."
print_status "Application will be available at: http://localhost:$PORT"

# Start Flask application in background
cd "$APP_DIR" && nohup python3 "$FLASK_APP" > /dev/null 2>&1 &
APP_PID=$!

# Wait a moment and check if the process is still running
sleep 2
if ps -p "$APP_PID" > /dev/null 2>&1; then
    print_success "$APP_NAME started successfully!"
    print_success "PID: $APP_PID"
    print_success "Access the dashboard at: http://localhost:$PORT"
    print_status "To stop the application, run: ./stop.sh"
else
    print_error "Failed to start $APP_NAME"
    exit 1
fi
