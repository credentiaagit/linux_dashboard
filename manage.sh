#!/bin/bash

# Linux Admin Dashboard - Management Script
# This script provides a menu-driven interface to manage the application

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/apps"
APP_NAME="Linux Admin Dashboard"

# Function to print colored output
print_header() {
    echo -e "${PURPLE}========================================${NC}"
    echo -e "${PURPLE}    $APP_NAME - Management Console${NC}"
    echo -e "${PURPLE}========================================${NC}"
}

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

print_menu() {
    echo
    echo -e "${CYAN}Available Commands:${NC}"
    echo -e "  ${GREEN}1)${NC} Start Application"
    echo -e "  ${GREEN}2)${NC} Stop Application"
    echo -e "  ${GREEN}3)${NC} Restart Application"
    echo -e "  ${GREEN}4)${NC} Show Status"
    echo -e "  ${GREEN}5)${NC} View Logs"
    echo -e "  ${GREEN}6)${NC} Install as System Service"
    echo -e "  ${GREEN}7)${NC} Uninstall System Service"
    echo -e "  ${GREEN}8)${NC} Backup Database"
    echo -e "  ${GREEN}9)${NC} Update Dependencies"
    echo -e "  ${GREEN}10)${NC} Invalidate All Sessions"
    echo -e "  ${GREEN}0)${NC} Exit"
    echo
}

# Change to application directory
cd "$APP_DIR" || {
    print_error "Cannot change to application directory: $APP_DIR"
    exit 1
}

# Main menu loop
while true; do
    clear
    print_header
    print_menu
    
    read -p "Enter your choice [0-10]: " choice
    echo
    
    case $choice in
        1)
            print_status "Starting $APP_NAME..."
            ./start.sh
            read -p "Press Enter to continue..."
            ;;
        2)
            print_status "Stopping $APP_NAME..."
            ./stop.sh
            read -p "Press Enter to continue..."
            ;;
        3)
            print_status "Restarting $APP_NAME..."
            ./restart.sh
            read -p "Press Enter to continue..."
            ;;
        4)
            ./status.sh
            read -p "Press Enter to continue..."
            ;;
        5)
            print_status "Showing recent logs..."
            if [ -f "app.log" ]; then
                echo -e "${CYAN}Recent log entries (last 20 lines):${NC}"
                tail -n 20 app.log
            else
                print_warning "Log file not found"
            fi
            echo
            read -p "Press Enter to continue..."
            ;;
        6)
            print_status "Installing as system service..."
            if [ -f "linux-admin-dashboard.service" ]; then
                sudo cp linux-admin-dashboard.service /etc/systemd/system/
                sudo systemctl daemon-reload
                sudo systemctl enable linux-admin-dashboard
                print_success "Service installed and enabled"
                print_status "Use 'sudo systemctl start linux-admin-dashboard' to start"
                print_status "Use 'sudo systemctl status linux-admin-dashboard' to check status"
            else
                print_error "Service file not found"
            fi
            read -p "Press Enter to continue..."
            ;;
        7)
            print_status "Uninstalling system service..."
            sudo systemctl stop linux-admin-dashboard 2>/dev/null
            sudo systemctl disable linux-admin-dashboard 2>/dev/null
            sudo rm -f /etc/systemd/system/linux-admin-dashboard.service
            sudo systemctl daemon-reload
            print_success "Service uninstalled"
            read -p "Press Enter to continue..."
            ;;
        8)
            print_status "Backing up database..."
            DB_PATH="instance/admin_dashboard.db"
            if [ -f "$DB_PATH" ]; then
                BACKUP_FILE="admin_dashboard_backup_$(date +%Y%m%d_%H%M%S).db"
                cp "$DB_PATH" "$BACKUP_FILE"
                print_success "Database backed up to: $BACKUP_FILE"
            else
                print_warning "Database file not found at: $DB_PATH"
            fi
            read -p "Press Enter to continue..."
            ;;
        9)
            print_status "Updating dependencies..."
            if [ -f "requirements.txt" ]; then
                pip3 install -r requirements.txt --upgrade
                print_success "Dependencies updated"
            else
                print_error "requirements.txt not found"
            fi
            read -p "Press Enter to continue..."
            ;;
        10)
            print_status "Invalidating all sessions..."
            python3 -c "
import secrets
import os
os.makedirs('instance', exist_ok=True)
secret_key = secrets.token_hex(32)
with open('instance/secret_key.txt', 'w') as f:
    f.write(secret_key)
print('All sessions invalidated - users will need to login again')
"
            print_success "All sessions have been invalidated"
            read -p "Press Enter to continue..."
            ;;
        0)
            print_status "Goodbye!"
            exit 0
            ;;
        *)
            print_error "Invalid option. Please try again."
            sleep 2
            ;;
    esac
done
