#!/bin/bash

# Linux Admin Dashboard - Status Script
# This script shows the status of the Flask application

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/apps/linux_dashboard"
APP_NAME="Linux Admin Dashboard"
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

# Change to application directory
cd "$APP_DIR" || {
    print_error "Cannot change to application directory: $APP_DIR"
    exit 1
}

echo "=========================================="
echo "    $APP_NAME - Status Check"
echo "=========================================="

# Check if Flask processes are running
FLASK_PIDS=$(pgrep -f "python3.*app.py" 2>/dev/null)

if [ -z "$FLASK_PIDS" ]; then
    print_warning "No running Flask processes found"
else
    print_success "Flask application is running"
    print_status "Process IDs: $FLASK_PIDS"
fi

# Check system resources
print_status "System Resources:"
MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.1f", $3/$2 * 100.0}')
CPU_LOAD=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')

print_status "  Memory Usage: ${MEMORY_USAGE}%"
print_status "  CPU Load: $CPU_LOAD"
print_status "  Disk Usage: ${DISK_USAGE}%"

# Check database
DB_PATH="instance/admin_dashboard.db"
if [ -f "$DB_PATH" ]; then
    print_success "Database file exists at: $DB_PATH"
    DB_SIZE=$(du -h "$DB_PATH" | cut -f1)
    print_status "Database size: $DB_SIZE"
else
    print_warning "Database file not found at: $DB_PATH"
fi

# Test application accessibility
print_status "Testing application accessibility..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT | grep -q "200\|302"; then
    print_success "Application is accessible at http://localhost:$PORT"
else
    print_warning "Application is not accessible at http://localhost:$PORT"
fi

echo "=========================================="