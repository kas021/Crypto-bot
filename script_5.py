# Create the data collector module
data_collector_code = '''"""
Data Collector Module
Handles real-time data collection from various crypto APIs and WebSocket feeds
"""

import asyncio
import json
import logging
import time
import requests
import websocket
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import sqlite3
import numpy as np

class DataCollector:
    """
    Collects real-time and historical cryptocurrency data
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.price_data = {}
        self.websocket_connections = {}
        self.is_running = False
        
        # API endpoints
        self.api_endpoints = {
            'coingecko': 'https://api.coingecko.com/api/v3',
            'coinmarketcap': 'https://pro-api.coinmarketcap.com/v1',
            'binance': 'https://api.binance.com/api/v3',
            'coinbase': 'https://api.exchange.coinbase.com'
        }
        
        # WebSocket URLs
        self.websocket_urls = {
            'binance': 'wss://stream.binance.com:9443/ws',
            'coinbase': 'wss://ws-feed.exchange.coinbase.com'
        }
        
    async def start(self):
        """Start data collection"""
        self.logger.info("Starting data collection...")
        self.is_running = True
        
        # Start WebSocket connections
        for exchange in self.config['data_sources']['websocket_feeds']:
            await self.start_websocket_feed(exchange)
        
        # Start periodic data updates
        asyncio.create_task(self.periodic_data_update())
    
    async def stop(self):
        """Stop data collection"""
        self.logger.info("Stopping data collection...")
        self.is_running = False
        
        # Close WebSocket connections
        for ws in self.websocket_connections.values():
            if ws:
                ws.close()
    
    async def get_market_data(self, symbol: str) -> Optional[Dict]:
        """Get current market data for a symbol"""
        try:
            if symbol in self.price_data:
                return self.price_data[symbol]
            
            # Fallback to API if no cached data
            return await self.fetch_market_data_api(symbol)
            
        except Exception as e:
            self.logger.error(f"Error getting market data for {symbol}: {e}")
            return None
    
    async def fetch_market_data_api(self, symbol: str) -> Optional[Dict]:
        """Fetch market data from REST API"""
        try:
            primary_source = self.config['data_sources']['primary']
            
            if primary_source == 'coingecko':
                return await self.fetch_coingecko_data(symbol)
            elif primary_source == 'binance':
                return await self.fetch_binance_data(symbol)
            elif primary_source == 'coinbase':
                return await self.fetch_coinbase_data(symbol)
            else:
                self.logger.warning(f"Unknown data source: {primary_source}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error fetching API data for {symbol}: {e}")
            return None
    
    async def fetch_coingecko_data(self, symbol: str) -> Optional[Dict]:
        """Fetch data from CoinGecko API"""
        try:
            # Convert symbol format (e.g., BTCGBP -> bitcoin)
            coin_id = self.convert_symbol_to_coingecko_id(symbol)
            
            # Current price
            price_url = f"{self.api_endpoints['coingecko']}/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': 'gbp',
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true'
            }
            
            response = requests.get(price_url, params=params, timeout=10)
            response.raise_for_status()
            price_data = response.json()
            
            if coin_id not in price_data:
                return None
            
            current_data = price_data[coin_id]
            
            # Historical data for technical analysis
            history_url = f"{self.api_endpoints['coingecko']}/coins/{coin_id}/market_chart"
            history_params = {
                'vs_currency': 'gbp',
                'days': '7',  # Last 7 days
                'interval': 'hourly'
            }
            
            history_response = requests.get(history_url, params=history_params, timeout=10)
            history_response.raise_for_status()
            history_data = history_response.json()
            
            # Process data
            prices = [price[1] for price in history_data.get('prices', [])]
            volumes = [vol[1] for vol in history_data.get('total_volumes', [])]
            
            market_data = {
                'symbol': symbol,
                'current_price': current_data.get('gbp', 0),
                'price_change_24h': current_data.get('gbp_24h_change', 0),
                'volume_24h': current_data.get('gbp_24h_vol', 0),
                'price_history': prices,
                'volume_history': volumes,
                'timestamp': datetime.now(),
                'source': 'coingecko'
            }
            
            # Cache the data
            self.price_data[symbol] = market_data
            
            # Store in database
            await self.store_market_data(market_data)
            
            return market_data
            
        except Exception as e:
            self.logger.error(f"Error fetching CoinGecko data: {e}")
            return None
    
    def convert_symbol_to_coingecko_id(self, symbol: str) -> str:
        """Convert trading symbol to CoinGecko coin ID"""
        symbol_map = {
            'BTCGBP': 'bitcoin',
            'ETHGBP': 'ethereum',
            'ADAGBP': 'cardano',
            'SOLGBP': 'solana',
            'DOTGBP': 'polkadot',
            'LINKGBP': 'chainlink',
            'LTCGBP': 'litecoin',
            'XRPGBP': 'ripple',
            'BNBGBP': 'binancecoin',
            'MATICGBP': 'matic-network'
        }
        return symbol_map.get(symbol, symbol.lower().replace('gbp', ''))
    
    async def fetch_binance_data(self, symbol: str) -> Optional[Dict]:
        """Fetch data from Binance API"""
        try:
            # Convert GBP symbols to USDT for Binance
            binance_symbol = symbol.replace('GBP', 'USDT')
            
            # Current ticker
            ticker_url = f"{self.api_endpoints['binance']}/ticker/24hr"
            params = {'symbol': binance_symbol}
            
            response = requests.get(ticker_url, params=params, timeout=10)
            response.raise_for_status()
            ticker_data = response.json()
            
            # Historical klines (candlestick data)
            klines_url = f"{self.api_endpoints['binance']}/klines"
            klines_params = {
                'symbol': binance_symbol,
                'interval': '1h',  # 1 hour intervals
                'limit': 168  # 7 days worth
            }
            
            klines_response = requests.get(klines_url, params=klines_params, timeout=10)
            klines_response.raise_for_status()
            klines_data = klines_response.json()
            
            # Process klines data
            prices = [float(kline[4]) for kline in klines_data]  # Close prices
            volumes = [float(kline[5]) for kline in klines_data]  # Volumes
            
            # Convert USD to GBP (simplified - would need exchange rate API)
            gbp_rate = 0.8  # Approximate conversion
            
            market_data = {
                'symbol': symbol,
                'current_price': float(ticker_data['lastPrice']) * gbp_rate,
                'price_change_24h': float(ticker_data['priceChangePercent']),
                'volume_24h': float(ticker_data['volume']) * gbp_rate,
                'price_history': [p * gbp_rate for p in prices],
                'volume_history': [v * gbp_rate for v in volumes],
                'timestamp': datetime.now(),
                'source': 'binance'
            }
            
            self.price_data[symbol] = market_data
            await self.store_market_data(market_data)
            
            return market_data
            
        except Exception as e:
            self.logger.error(f"Error fetching Binance data: {e}")
            return None
    
    async def start_websocket_feed(self, exchange: str):
        """Start WebSocket feed for real-time data"""
        try:
            if exchange == 'binance':
                await self.start_binance_websocket()
            elif exchange == 'coinbase':
                await self.start_coinbase_websocket()
        except Exception as e:
            self.logger.error(f"Error starting WebSocket for {exchange}: {e}")
    
    async def start_binance_websocket(self):
        """Start Binance WebSocket stream"""
        try:
            symbols = [s.replace('GBP', 'USDT').lower() for s in self.config['trading']['symbols']]
            stream_names = [f"{symbol}@ticker" for symbol in symbols]
            stream_url = f"{self.websocket_urls['binance']}/{'/'.join(stream_names)}"
            
            def on_message(ws, message):
                try:
                    data = json.loads(message)
                    if 's' in data:  # Ticker data
                        symbol = data['s'].replace('USDT', 'GBP')
                        price = float(data['c']) * 0.8  # Convert to GBP
                        
                        # Update cached data
                        if symbol in self.price_data:
                            self.price_data[symbol]['current_price'] = price
                            self.price_data[symbol]['timestamp'] = datetime.now()
                        
                        self.logger.debug(f"WebSocket update: {symbol} = £{price:.2f}")
                        
                except Exception as e:
                    self.logger.error(f"Error processing WebSocket message: {e}")
            
            def on_error(ws, error):
                self.logger.error(f"Binance WebSocket error: {error}")
            
            def on_close(ws, close_status_code, close_msg):
                self.logger.warning("Binance WebSocket connection closed")
            
            def on_open(ws):
                self.logger.info("Binance WebSocket connection opened")
            
            ws = websocket.WebSocketApp(
                stream_url,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
                on_open=on_open
            )
            
            self.websocket_connections['binance'] = ws
            
            # Run WebSocket in separate thread
            def run_websocket():
                ws.run_forever()
            
            thread = threading.Thread(target=run_websocket)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            self.logger.error(f"Error setting up Binance WebSocket: {e}")
    
    async def periodic_data_update(self):
        """Periodically update market data"""
        while self.is_running:
            try:
                for symbol in self.config['trading']['symbols']:
                    await self.fetch_market_data_api(symbol)
                    await asyncio.sleep(1)  # Rate limiting
                
                # Wait before next update cycle
                await asyncio.sleep(300)  # Update every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Error in periodic data update: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def store_market_data(self, market_data: dict):
        """Store market data in database"""
        try:
            conn = sqlite3.connect(self.config['database']['path'])
            cursor = conn.cursor()
            
            # Get latest technical indicators (simplified)
            price_history = market_data.get('price_history', [])
            if len(price_history) >= 20:
                # Simple RSI calculation
                changes = np.diff(price_history[-15:])
                gains = np.mean([c for c in changes if c > 0])
                losses = np.mean([-c for c in changes if c < 0])
                rsi = 100 - (100 / (1 + gains / losses)) if losses > 0 else 50
            else:
                rsi = 50
            
            cursor.execute("""
                INSERT INTO market_data 
                (timestamp, symbol, price, volume, rsi, macd, bb_upper, bb_lower)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                market_data['timestamp'],
                market_data['symbol'],
                market_data['current_price'],
                market_data.get('volume_24h', 0),
                rsi,
                0,  # MACD placeholder
                0,  # BB upper placeholder
                0   # BB lower placeholder
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error storing market data: {e}")
    
    def get_cached_data(self, symbol: str) -> Optional[Dict]:
        """Get cached market data"""
        return self.price_data.get(symbol)
    
    def get_data_status(self) -> Dict:
        """Get status of data collection"""
        return {
            'is_running': self.is_running,
            'cached_symbols': list(self.price_data.keys()),
            'websocket_connections': list(self.websocket_connections.keys()),
            'last_update_times': {
                symbol: data.get('timestamp', 'Never').isoformat() if hasattr(data.get('timestamp', 'Never'), 'isoformat') else str(data.get('timestamp', 'Never'))
                for symbol, data in self.price_data.items()
            }
        }
'''

# Save the data collector file
with open('data_collector.py', 'w') as f:
    f.write(data_collector_code)

print("✅ Created data_collector.py - Real-time data collection module")
print(f"📄 File size: {len(data_collector_code)} characters")

# Create the web interface module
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
        html_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Crypto Trading Bot Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #1a1a1a;
            color: #ffffff;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2em;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .stat-card {
            background-color: #2d2d2d;
            padding: 20px;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .stat-card h3 {
            margin: 0 0 10px 0;
            color: #667eea;
        }
        .stat-value {
            font-size: 1.8em;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .positive { color: #4CAF50; }
        .negative { color: #f44336; }
        .neutral { color: #ffffff; }
        .content-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        .content-panel {
            background-color: #2d2d2d;
            padding: 20px;
            border-radius: 10px;
        }
        .content-panel h3 {
            margin: 0 0 15px 0;
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        .trade-item {
            background-color: #3d3d3d;
            margin-bottom: 10px;
            padding: 10px;
            border-radius: 5px;
            border-left: 3px solid #667eea;
        }
        .trade-item .time {
            font-size: 0.8em;
            color: #aaa;
        }
        .position-item {
            display: flex;
            justify-content: space-between;
            padding: 10px;
            background-color: #3d3d3d;
            margin-bottom: 10px;
            border-radius: 5px;
        }
        .status-indicator {
            display: inline-block;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            margin-right: 10px;
        }
        .status-running { background-color: #4CAF50; }
        .status-stopped { background-color: #f44336; }
        .refresh-btn {
            background-color: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            margin-top: 10px;
        }
        .refresh-btn:hover {
            background-color: #5a6fd8;
        }
        @media (max-width: 768px) {
            .content-grid {
                grid-template-columns: 1fr;
            }
        }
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
        // Auto-refresh data every 30 seconds
        setInterval(function() {
            loadAllData();
        }, 30000);

        // Load all data on page load
        window.onload = function() {
            loadAllData();
        };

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
                
                const tradesHtml = trades.slice(0, 5).map(trade => `
                    <div class="trade-item">
                        <strong>${trade.side} ${trade.symbol}</strong>
                        <div>Quantity: ${parseFloat(trade.quantity).toFixed(6)} | Price: £${parseFloat(trade.price).toFixed(2)}</div>
                        <div class="time">${new Date(trade.timestamp).toLocaleString()}</div>
                        <div class="${trade.profit_loss >= 0 ? 'positive' : 'negative'}">
                            P/L: £${parseFloat(trade.profit_loss || 0).toFixed(2)}
                        </div>
                    </div>
                `).join('');
                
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
                
                const positions = data.positions || {};
                const positionsHtml = Object.entries(positions).map(([symbol, position]) => `
                    <div class="position-item">
                        <div>
                            <strong>${symbol}</strong><br>
                            <small>Qty: ${parseFloat(position.quantity).toFixed(6)}</small>
                        </div>
                        <div>
                            <strong>£${parseFloat(position.avg_price).toFixed(2)}</strong><br>
                            <small>Avg Price</small>
                        </div>
                    </div>
                `).join('');
                
                document.getElementById('currentPositions').innerHTML = positionsHtml || '<p>No open positions</p>';
            } catch (error) {
                console.error('Error loading positions:', error);
                document.getElementById('currentPositions').innerHTML = '<p>Error loading positions</p>';
            }
        }

        async function loadMarketData() {
            try {
                const response = await fetch('/api/market_data');
                const data = await response.json();
                
                const marketHtml = Object.entries(data).map(([symbol, market]) => `
                    <div class="position-item">
                        <div>
                            <strong>${symbol}</strong><br>
                            <small class="${market.price_change_24h >= 0 ? 'positive' : 'negative'}">
                                ${market.price_change_24h >= 0 ? '+' : ''}${parseFloat(market.price_change_24h).toFixed(2)}%
                            </small>
                        </div>
                        <div>
                            <strong>£${parseFloat(market.current_price).toFixed(2)}</strong><br>
                            <small>Vol: £${parseFloat(market.volume_24h || 0).toFixed(0)}</small>
                        </div>
                    </div>
                `).join('');
                
                document.getElementById('marketData').innerHTML = marketHtml || '<p>No market data available</p>';
            } catch (error) {
                console.error('Error loading market data:', error);
                document.getElementById('marketData').innerHTML = '<p>Error loading market data</p>';
            }
        }

        async function loadPerformanceData() {
            try {
                const response = await fetch('/api/performance');
                const data = await response.json();
                
                const performanceHtml = `
                    <div class="position-item">
                        <span>Win Rate:</span>
                        <span class="positive">${(data.win_rate || 0).toFixed(1)}%</span>
                    </div>
                    <div class="position-item">
                        <span>Profit Factor:</span>
                        <span class="${data.profit_factor >= 1 ? 'positive' : 'negative'}">${(data.profit_factor || 0).toFixed(2)}</span>
                    </div>
                    <div class="position-item">
                        <span>Max Drawdown:</span>
                        <span class="negative">${(data.max_drawdown || 0).toFixed(1)}%</span>
                    </div>
                    <div class="position-item">
                        <span>Sharpe Ratio:</span>
                        <span class="${data.sharpe_ratio >= 0 ? 'positive' : 'negative'}">${(data.sharpe_ratio || 0).toFixed(2)}</span>
                    </div>
                `;
                
                document.getElementById('performanceMetrics').innerHTML = performanceHtml;
                
                // Update main stats
                if (data.win_rate !== undefined) {
                    document.getElementById('winRate').textContent = `Win Rate: ${data.win_rate.toFixed(1)}%`;
                }
            } catch (error) {
                console.error('Error loading performance data:', error);
                document.getElementById('performanceMetrics').innerHTML = '<p>Error loading performance data</p>';
            }
        }
    </script>
</body>
</html>
        '''
        return html_template
    
    def get_bot_status(self) -> dict:
        """Get current bot status"""
        try:
            # This would be connected to the actual bot instance
            return {
                'is_running': True,  # Placeholder
                'portfolio_value': 100.0,
                'total_trades': 0,
                'uptime': str(datetime.now()),
                'active_strategies': ['momentum', 'mean_reversion'],
                'data_sources_active': True
            }
        except Exception as e:
            self.logger.error(f"Error getting bot status: {e}")
            return {'error': str(e)}
    
    def get_recent_trades(self, limit: int = 20) -> list:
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
    
    def get_portfolio_status(self) -> dict:
        """Get current portfolio status"""
        try:
            # This would be connected to the actual bot instance
            return {
                'portfolio_value': 100.0,
                'cash_balance': 50.0,
                'positions': {},
                'total_return': 0.0,
                'daily_pnl': 0.0
            }
        except Exception as e:
            self.logger.error(f"Error getting portfolio status: {e}")
            return {'error': str(e)}
    
    def get_market_data(self) -> dict:
        """Get current market data"""
        try:
            # This would be connected to the data collector
            return {
                'BTCGBP': {
                    'current_price': 30000.0,
                    'price_change_24h': 2.5,
                    'volume_24h': 1000000
                }
            }
        except Exception as e:
            self.logger.error(f"Error getting market data: {e}")
            return {}
    
    def get_performance_metrics(self) -> dict:
        """Get performance metrics"""
        try:
            return {
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0,
                'total_return': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0
            }
        except Exception as e:
            self.logger.error(f"Error getting performance metrics: {e}")
            return {'error': str(e)}
    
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