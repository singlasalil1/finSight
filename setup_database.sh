#!/bin/bash

# FinSight Database Setup Script
# This script sets up PostgreSQL database for FinSight

set -e  # Exit on error

echo "🚀 FinSight Database Setup"
echo "=========================="
echo ""

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL is not installed."
    echo ""
    echo "Installing PostgreSQL..."

    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install postgresql@14
            brew services start postgresql@14
            echo "✓ PostgreSQL installed and started"
        else
            echo "Please install Homebrew first: https://brew.sh"
            exit 1
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        sudo apt-get update
        sudo apt-get install -y postgresql postgresql-contrib
        sudo systemctl start postgresql
        sudo systemctl enable postgresql
        echo "✓ PostgreSQL installed and started"
    else
        echo "Please install PostgreSQL manually for your OS"
        exit 1
    fi
else
    echo "✓ PostgreSQL is already installed"
fi

echo ""
echo "Checking PostgreSQL status..."

if [[ "$OSTYPE" == "darwin"* ]]; then
    brew services list | grep postgresql || true
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    sudo systemctl status postgresql --no-pager || true
fi

echo ""
echo "Creating database and user..."
echo ""

# Create database and user
psql postgres -c "DROP DATABASE IF EXISTS finsight_db;" 2>/dev/null || true
psql postgres -c "DROP USER IF EXISTS finsight_user;" 2>/dev/null || true

psql postgres -c "CREATE DATABASE finsight_db;"
psql postgres -c "CREATE USER finsight_user WITH PASSWORD 'finsight_pass';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE finsight_db TO finsight_user;"

# For PostgreSQL 15+, grant schema privileges
psql finsight_db -c "GRANT ALL ON SCHEMA public TO finsight_user;" 2>/dev/null || true
psql finsight_db -c "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO finsight_user;" 2>/dev/null || true

echo ""
echo "✅ Database setup complete!"
echo ""
echo "Database Details:"
echo "  Database: finsight_db"
echo "  User: finsight_user"
echo "  Password: finsight_pass"
echo "  Host: localhost"
echo "  Port: 5432"
echo ""
echo "Connection String:"
echo "  postgresql://finsight_user:finsight_pass@localhost/finsight_db"
echo ""
echo "Next steps:"
echo "  1. cd backend"
echo "  2. python3 -m venv venv"
echo "  3. source venv/bin/activate"
echo "  4. pip install -r requirements.txt"
echo "  5. python init_db.py"
echo ""
