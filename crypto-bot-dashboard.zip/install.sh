#!/bin/bash

# Crypto Trading Bot Installation Script for Raspberry Pi
# Author: AI Assistant
# Version: 1.0

echo "🤖 Crypto Trading Bot - Raspberry Pi Installation"
echo "================================================="

# Check if running on Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    echo "⚠️  Warning: This script is optimized for Raspberry Pi"
    echo "   It may work on other Linux systems but is not tested"
    echo ""
fi

# Update system
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
echo "🐍 Installing Python dependencies..."
sudo apt install -y python3 python3-pip python3-venv git sqlite3

# Install system dependencies for technical analysis
echo "📊 Installing TA-Lib dependencies..."
sudo apt install -y build-essential wget

# Download and install TA-Lib
echo "📈 Installing TA-Lib library..."
cd /tmp
wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
tar -xzf ta-lib-0.4.0-src.tar.gz
cd ta-lib/
./configure --prefix=/usr
make
sudo make install
cd ~

# Create virtual environment
echo "🔧 Setting up Python virtual environment..."
python3 -m venv crypto_bot_env
source crypto_bot_env/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python packages
echo "📚 Installing Python packages..."
pip install -r requirements.txt

# Create directories
echo "📁 Creating directories..."
mkdir -p logs data strategies web backtest models

# Setup database
echo "🗄️  Setting up database..."
python3 -c "
import sqlite3
import json

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

# Create database
conn = sqlite3.connect(config['database']['path'])
cursor = conn.cursor()

# Create tables
cursor.execute('''
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        symbol TEXT,
        side TEXT,
        quantity REAL,
        price REAL,
        strategy TEXT,
        profit_loss REAL,
        portfolio_value REAL
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS market_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        symbol TEXT,
        price REAL,
        volume REAL,
        rsi REAL,
        macd REAL,
        bb_upper REAL,
        bb_lower REAL
    )
''')

conn.commit()
conn.close()
print('✅ Database initialized')
"

# Create systemd service file
echo "⚙️  Creating systemd service..."
sudo tee /etc/systemd/system/crypto-bot.service > /dev/null <<EOF
[Unit]
Description=Crypto Trading Bot
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=$(pwd)
Environment=PATH=$(pwd)/crypto_bot_env/bin
ExecStart=$(pwd)/crypto_bot_env/bin/python crypto_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable service
sudo systemctl daemon-reload
sudo systemctl enable crypto-bot.service

# Create startup script
cat > start_bot.sh << 'EOF'
#!/bin/bash
echo "🤖 Starting Crypto Trading Bot..."
source crypto_bot_env/bin/activate
python3 crypto_bot.py
EOF

chmod +x start_bot.sh

# Create stop script
cat > stop_bot.sh << 'EOF'
#!/bin/bash
echo "⏹️  Stopping Crypto Trading Bot..."
sudo systemctl stop crypto-bot.service
echo "Bot stopped"
EOF

chmod +x stop_bot.sh

# Create status script
cat > status_bot.sh << 'EOF'
#!/bin/bash
echo "📊 Crypto Trading Bot Status"
echo "=========================="
sudo systemctl status crypto-bot.service --no-pager
echo ""
echo "🌐 Web Interface:"
echo "   http://$(hostname -I | awk '{print $1}'):8080"
echo ""
echo "📝 Recent logs:"
tail -n 20 logs/crypto_bot.log 2>/dev/null || echo "No logs found yet"
EOF

chmod +x status_bot.sh

# Set permissions
chmod 755 *.py
chmod 644 *.json
chmod 644 requirements.txt

echo ""
echo "🎉 Installation Complete!"
echo "========================"
echo ""
echo "📋 Next Steps:"
echo "1. Review and edit config.json for your preferences"
echo "2. Start the bot: ./start_bot.sh"
echo "3. Check status: ./status_bot.sh"
echo "4. Access web interface: http://$(hostname -I | awk '{print $1}'):8080"
echo ""
echo "🔧 Service Commands:"
echo "   Start:  sudo systemctl start crypto-bot.service"
echo "   Stop:   sudo systemctl stop crypto-bot.service"
echo "   Status: sudo systemctl status crypto-bot.service"
echo "   Logs:   journalctl -u crypto-bot.service -f"
echo ""
echo "⚠️  IMPORTANT:"
echo "   - This bot starts in PAPER TRADING mode with £100 virtual money"
echo "   - Review all settings before enabling real trading"
echo "   - Monitor the bot's performance before risking real money"
echo ""
echo "Happy Trading! 🚀"
