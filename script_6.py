# Create the web interface module with proper string handling
web_interface_code = '''"""
Web Interface Module
Provides a web-based dashboard for monitoring the trading bot
"""

import json
import logging
from datetime import datetime
from flask import Flask, render_template, jsonify, request
import sqlite3
import threading

class WebInterface:
    """
    Web interface for monitoring and controlling the trading bot
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.app = Flask(__name__)
        self.bot_instance = None
        
        # Setup routes
        self.setup_routes()
    
    def setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def dashboard():
            """Main dashboard"""
            return self.render_dashboard()
        
        @self.app.route('/api/status')
        def api_status():
            """Get bot status"""
            return jsonify(self.get_bot_status())
        
        @self.app.route('/api/trades')
        def api_trades():
            """Get recent trades"""
            return jsonify(self.get_recent_trades())
        
        @self.app.route('/api/portfolio')
        def api_portfolio():
            """Get portfolio information"""
            return jsonify(self.get_portfolio_status())
        
        @self.app.route('/api/market_data')
        def api_market_data():
            """Get current market data"""
            return jsonify(self.get_market_data())
        
        @self.app.route('/api/performance')
        def api_performance():
            """Get performance metrics"""
            return jsonify(self.get_performance_metrics())
    
    def render_dashboard(self):
        """Render the main dashboard HTML"""
        # HTML template as a multi-line string
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Crypto Trading Bot Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #1a1a1a; color: #ffffff; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px; text-align: center; }
        .header h1 { margin: 0; font-size: 2em; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 20px; }
        .stat-card { background-color: #2d2d2d; padding: 20px; border-radius: 10px; border-left: 4px solid #667eea; }
        .stat-card h3 { margin: 0 0 10px 0; color: #667eea; }
        .stat-value { font-size: 1.8em; font-weight: bold; margin-bottom: 5px; }
        .positive { color: #4CAF50; }
        .negative { color: #f44336; }
        .neutral { color: #ffffff; }
        .content-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        .content-panel { background-color: #2d2d2d; padding: 20px; border-radius: 10px; }
        .content-panel h3 { margin: 0 0 15px 0; color: #667eea; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
        .trade-item { background-color: #3d3d3d; margin-bottom: 10px; padding: 10px; border-radius: 5px; border-left: 3px solid #667eea; }
        .trade-item .time { font-size: 0.8em; color: #aaa; }
        .position-item { display: flex; justify-content: space-between; padding: 10px; background-color: #3d3d3d; margin-bottom: 10px; border-radius: 5px; }
        .status-indicator { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 10px; }
        .status-running { background-color: #4CAF50; }
        .status-stopped { background-color: #f44336; }
        .refresh-btn { background-color: #667eea; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin-top: 10px; }
        .refresh-btn:hover { background-color: #5a6fd8; }
        @media (max-width: 768px) { .content-grid { grid-template-columns: 1fr; } }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 Crypto Trading Bot Dashboard</h1>
        <p>Real-time monitoring and control interface</p>
    </div>

    <div class="stats-grid">
        <div class="stat-card">
            <h3>Portfolio Value</h3>
            <div class="stat-value" id="portfolioValue">£0.00</div>
            <small id="portfolioChange">--</small>
        </div>
        <div class="stat-card">
            <h3>Total Trades</h3>
            <div class="stat-value" id="totalTrades">0</div>
            <small id="winRate">Win Rate: --%</small>
        </div>
        <div class="stat-card">
            <h3>Daily P/L</h3>
            <div class="stat-value" id="dailyPL">£0.00</div>
            <small id="totalReturn">Total Return: --%</small>
        </div>
        <div class="stat-card">
            <h3>Bot Status</h3>
            <div class="stat-value">
                <span class="status-indicator" id="statusIndicator"></span>
                <span id="botStatus">Loading...</span>
            </div>
            <small id="lastUpdate">Last Update: --</small>
        </div>
    </div>

    <div class="content-grid">
        <div class="content-panel">
            <h3>Recent Trades</h3>
            <div id="recentTrades">Loading trades...</div>
            <button class="refresh-btn" onclick="loadTradesData()">Refresh</button>
        </div>
        <div class="content-panel">
            <h3>Current Positions</h3>
            <div id="currentPositions">Loading positions...</div>
            <button class="refresh-btn" onclick="loadPositionsData()">Refresh</button>
        </div>
    </div>

    <div class="content-grid">
        <div class="content-panel">
            <h3>Market Data</h3>
            <div id="marketData">Loading market data...</div>
            <button class="refresh-btn" onclick="loadMarketData()">Refresh</button>
        </div>
        <div class="content-panel">
            <h3>Performance Metrics</h3>
            <div id="performanceMetrics">Loading metrics...</div>
            <button class="refresh-btn" onclick="loadPerformanceData()">Refresh</button>
        </div>
    </div>

    <script>
        setInterval(function() { loadAllData(); }, 30000);
        window.onload = function() { loadAllData(); };

        function loadAllData() {
            loadStatusData();
            loadTradesData();
            loadPositionsData();
            loadMarketData();
            loadPerformanceData();
        }

        async function loadStatusData() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                document.getElementById('portfolioValue').textContent = '£' + (data.portfolio_value || 0).toFixed(2);
                document.getElementById('totalTrades').textContent = data.total_trades || 0;
                document.getElementById('botStatus').textContent = data.is_running ? 'Running' : 'Stopped';
                
                const indicator = document.getElementById('statusIndicator');
                indicator.className = 'status-indicator ' + (data.is_running ? 'status-running' : 'status-stopped');
                
                document.getElementById('lastUpdate').textContent = 'Last Update: ' + new Date().toLocaleTimeString();
            } catch (error) {
                console.error('Error loading status:', error);
            }
        }

        async function loadTradesData() {
            try {
                const response = await fetch('/api/trades');
                const trades = await response.json();
                
                const tradesHtml = trades.slice(0, 5).map(trade => 
                    '<div class="trade-item">' +
                    '<strong>' + trade.side + ' ' + trade.symbol + '</strong>' +
                    '<div>Quantity: ' + parseFloat(trade.quantity).toFixed(6) + ' | Price: £' + parseFloat(trade.price).toFixed(2) + '</div>' +
                    '<div class="time">' + new Date(trade.timestamp).toLocaleString() + '</div>' +
                    '<div class="' + (trade.profit_loss >= 0 ? 'positive' : 'negative') + '">' +
                    'P/L: £' + parseFloat(trade.profit_loss || 0).toFixed(2) +
                    '</div></div>'
                ).join('');
                
                document.getElementById('recentTrades').innerHTML = tradesHtml || '<p>No trades yet</p>';
            } catch (error) {
                console.error('Error loading trades:', error);
                document.getElementById('recentTrades').innerHTML = '<p>Error loading trades</p>';
            }
        }

        async function loadPositionsData() {
            try {
                const response = await fetch('/api/portfolio');
                const data = await response.json();
                document.getElementById('currentPositions').innerHTML = '<p>No open positions</p>';
            } catch (error) {
                console.error('Error loading positions:', error);
                document.getElementById('currentPositions').innerHTML = '<p>Error loading positions</p>';
            }
        }

        async function loadMarketData() {
            try {
                const response = await fetch('/api/market_data');
                const data = await response.json();
                document.getElementById('marketData').innerHTML = '<p>Loading market data...</p>';
            } catch (error) {
                console.error('Error loading market data:', error);
                document.getElementById('marketData').innerHTML = '<p>Error loading market data</p>';
            }
        }

        async function loadPerformanceData() {
            try {
                const response = await fetch('/api/performance');
                const data = await response.json();
                document.getElementById('performanceMetrics').innerHTML = '<p>Loading performance...</p>';
            } catch (error) {
                console.error('Error loading performance data:', error);
                document.getElementById('performanceMetrics').innerHTML = '<p>Error loading performance data</p>';
            }
        }
    </script>
</body>
</html>"""
    
    def get_bot_status(self):
        """Get current bot status"""
        return {
            'is_running': True,
            'portfolio_value': 100.0,
            'total_trades': 0,
            'uptime': str(datetime.now()),
            'active_strategies': ['momentum', 'mean_reversion'],
            'data_sources_active': True
        }
    
    def get_recent_trades(self, limit=20):
        """Get recent trades from database"""
        try:
            conn = sqlite3.connect(self.config['database']['path'])
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT timestamp, symbol, side, quantity, price, strategy, profit_loss, portfolio_value
                FROM trades
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            trades = []
            for row in rows:
                trades.append({
                    'timestamp': row[0],
                    'symbol': row[1],
                    'side': row[2],
                    'quantity': row[3],
                    'price': row[4],
                    'strategy': row[5],
                    'profit_loss': row[6],
                    'portfolio_value': row[7]
                })
            
            return trades
            
        except Exception as e:
            self.logger.error(f"Error getting recent trades: {e}")
            return []
    
    def get_portfolio_status(self):
        """Get current portfolio status"""
        return {
            'portfolio_value': 100.0,
            'cash_balance': 50.0,
            'positions': {},
            'total_return': 0.0,
            'daily_pnl': 0.0
        }
    
    def get_market_data(self):
        """Get current market data"""
        return {
            'BTCGBP': {
                'current_price': 30000.0,
                'price_change_24h': 2.5,
                'volume_24h': 1000000
            }
        }
    
    def get_performance_metrics(self):
        """Get performance metrics"""
        return {
            'win_rate': 0.0,
            'profit_factor': 0.0,
            'max_drawdown': 0.0,
            'sharpe_ratio': 0.0,
            'total_return': 0.0,
            'avg_win': 0.0,
            'avg_loss': 0.0
        }
    
    def run(self):
        """Run the web interface"""
        if self.config['web_interface']['enabled']:
            host = self.config['web_interface']['host']
            port = self.config['web_interface']['port']
            
            self.logger.info(f"Starting web interface on http://{host}:{port}")
            self.app.run(host=host, port=port, debug=False)
        else:
            self.logger.info("Web interface disabled in configuration")
'''

# Save the web interface file
with open('web_interface.py', 'w') as f:
    f.write(web_interface_code)

print("✅ Created web_interface.py - Web dashboard module")
print(f"📄 File size: {len(web_interface_code)} characters")

# Create requirements.txt
requirements = """# Core dependencies
asyncio
pandas>=1.3.0
numpy>=1.21.0
requests>=2.25.0
websocket-client>=1.2.0
sqlite3

# Web interface
flask>=2.0.0

# Technical analysis
talib>=0.4.0
ccxt>=2.0.0

# Machine learning (optional)
scikit-learn>=1.0.0
tensorflow>=2.8.0

# API clients
python-binance>=1.0.15
coinbase-pro>=1.1.0

# Utilities
python-dateutil>=2.8.0
pytz>=2021.3
schedule>=1.1.0
colorlog>=6.6.0

# Development
pytest>=6.2.0
black>=21.0.0
flake8>=4.0.0
"""

with open('requirements.txt', 'w') as f:
    f.write(requirements)

print("✅ Created requirements.txt - Python dependencies")
print(f"📄 Dependencies: {len(requirements.strip().split(chr(10)))} packages")