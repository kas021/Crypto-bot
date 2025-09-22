# Create the main crypto trading bot code
main_bot_code = '''
#!/usr/bin/env python3
"""
Advanced Crypto Trading Bot for Raspberry Pi
Supports multiple strategies, risk management, and real-time monitoring
Author: AI Assistant
Version: 1.0
"""

import json
import time
import logging
import asyncio
import websocket
import threading
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import sqlite3
import signal
import sys
import os

# Import our custom modules
from strategies import MomentumStrategy, MeanReversionStrategy, VolumeBreakoutStrategy
from indicators import TechnicalIndicators
from risk_management import RiskManager
from data_collector import DataCollector
from web_interface import WebInterface

class CryptoTradingBot:
    """
    Main trading bot class that orchestrates all components
    """
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self.load_config(config_path)
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.data_collector = DataCollector(self.config)
        self.risk_manager = RiskManager(self.config)
        self.indicators = TechnicalIndicators()
        self.web_interface = WebInterface(self.config)
        
        # Initialize strategies
        self.strategies = {
            'momentum': MomentumStrategy(self.config),
            'mean_reversion': MeanReversionStrategy(self.config),
            'volume_breakout': VolumeBreakoutStrategy(self.config)
        }
        
        # Trading state
        self.is_running = False
        self.positions = {}
        self.portfolio_value = self.config['paper_trading']['initial_balance']
        self.trades_history = []
        self.market_data = {}
        
        # Performance tracking
        self.start_time = datetime.now()
        self.total_trades = 0
        self.winning_trades = 0
        self.total_profit = 0.0
        
        self.setup_database()
        self.setup_signal_handlers()
        
    def load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"Config file {config_path} not found")
            sys.exit(1)
        except json.JSONDecodeError:
            self.logger.error(f"Invalid JSON in config file {config_path}")
            sys.exit(1)
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler(self.config['logging']['file']),
                logging.StreamHandler()
            ]
        )
    
    def setup_database(self):
        """Initialize SQLite database for storing trade data"""
        conn = sqlite3.connect(self.config['database']['path'])
        cursor = conn.cursor()
        
        # Create trades table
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
        
        # Create market_data table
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
        
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.is_running = False
    
    async def run(self):
        """Main trading loop"""
        self.logger.info("Starting Crypto Trading Bot...")
        self.is_running = True
        
        # Start web interface in separate thread
        web_thread = threading.Thread(target=self.web_interface.run)
        web_thread.daemon = True
        web_thread.start()
        
        # Start data collection
        await self.data_collector.start()
        
        # Main trading loop
        while self.is_running:
            try:
                await self.trading_cycle()
                await asyncio.sleep(self.config['bot']['update_interval'])
                
            except Exception as e:
                self.logger.error(f"Error in trading cycle: {e}")
                await asyncio.sleep(10)  # Wait before retrying
        
        self.logger.info("Trading bot stopped")
    
    async def trading_cycle(self):
        """Single trading cycle - analyze market and execute trades"""
        current_time = datetime.now()
        
        # Get latest market data
        for symbol in self.config['trading']['symbols']:
            market_data = await self.data_collector.get_market_data(symbol)
            if market_data:
                self.market_data[symbol] = market_data
                await self.analyze_and_trade(symbol, market_data)
        
        # Update performance metrics
        self.update_performance_metrics()
        
        # Log portfolio status
        if self.total_trades % 100 == 0:  # Log every 100 cycles
            self.log_portfolio_status()
    
    async def analyze_and_trade(self, symbol: str, market_data: dict):
        """Analyze market data and execute trades based on strategies"""
        try:
            # Calculate technical indicators
            indicators = self.indicators.calculate_all(market_data['price_history'])
            
            # Check each strategy
            for strategy_name, strategy in self.strategies.items():
                if not self.config['strategies'][strategy_name]['enabled']:
                    continue
                
                signal = strategy.analyze(market_data, indicators)
                
                if signal['action'] in ['BUY', 'SELL']:
                    # Apply risk management
                    if self.risk_manager.should_execute_trade(signal, self.positions, self.portfolio_value):
                        await self.execute_trade(symbol, signal, strategy_name)
            
        except Exception as e:
            self.logger.error(f"Error analyzing {symbol}: {e}")
    
    async def execute_trade(self, symbol: str, signal: dict, strategy: str):
        """Execute a trade based on signal"""
        try:
            current_price = self.market_data[symbol]['current_price']
            
            # Calculate position size based on risk management
            position_size = self.risk_manager.calculate_position_size(
                self.portfolio_value, 
                current_price,
                signal.get('confidence', 0.5)
            )
            
            if signal['action'] == 'BUY':
                await self.buy_asset(symbol, position_size, current_price, strategy, signal)
            elif signal['action'] == 'SELL':
                await self.sell_asset(symbol, position_size, current_price, strategy, signal)
                
        except Exception as e:
            self.logger.error(f"Error executing trade for {symbol}: {e}")
    
    async def buy_asset(self, symbol: str, quantity: float, price: float, strategy: str, signal: dict):
        """Execute buy order"""
        if self.config['paper_trading']['enabled']:
            # Paper trading simulation
            total_cost = quantity * price
            
            if total_cost <= self.portfolio_value:
                self.portfolio_value -= total_cost
                
                if symbol not in self.positions:
                    self.positions[symbol] = {'quantity': 0, 'avg_price': 0}
                
                # Update position
                old_quantity = self.positions[symbol]['quantity']
                old_avg_price = self.positions[symbol]['avg_price']
                
                new_quantity = old_quantity + quantity
                new_avg_price = ((old_quantity * old_avg_price) + (quantity * price)) / new_quantity
                
                self.positions[symbol] = {
                    'quantity': new_quantity,
                    'avg_price': new_avg_price
                }
                
                self.log_trade('BUY', symbol, quantity, price, strategy, 0, signal)
                self.logger.info(f"BUY {quantity:.6f} {symbol} at {price:.2f} using {strategy}")
        
        else:
            # Real trading would connect to exchange API here
            self.logger.warning("Real trading not implemented - enable paper trading")
    
    async def sell_asset(self, symbol: str, quantity: float, price: float, strategy: str, signal: dict):
        """Execute sell order"""
        if self.config['paper_trading']['enabled']:
            if symbol in self.positions and self.positions[symbol]['quantity'] >= quantity:
                # Calculate profit/loss
                avg_buy_price = self.positions[symbol]['avg_price']
                profit_loss = (price - avg_buy_price) * quantity
                
                # Update portfolio
                self.portfolio_value += quantity * price
                self.positions[symbol]['quantity'] -= quantity
                
                if self.positions[symbol]['quantity'] <= 0:
                    del self.positions[symbol]
                
                self.total_profit += profit_loss
                if profit_loss > 0:
                    self.winning_trades += 1
                
                self.log_trade('SELL', symbol, quantity, price, strategy, profit_loss, signal)
                self.logger.info(f"SELL {quantity:.6f} {symbol} at {price:.2f} using {strategy}, P/L: {profit_loss:.2f}")
        else:
            # Real trading would connect to exchange API here
            self.logger.warning("Real trading not implemented - enable paper trading")
    
    def log_trade(self, side: str, symbol: str, quantity: float, price: float, 
                  strategy: str, profit_loss: float, signal: dict):
        """Log trade to database"""
        conn = sqlite3.connect(self.config['database']['path'])
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO trades (timestamp, symbol, side, quantity, price, strategy, profit_loss, portfolio_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (datetime.now(), symbol, side, quantity, price, strategy, profit_loss, self.portfolio_value))
        
        conn.commit()
        conn.close()
        
        self.total_trades += 1
    
    def update_performance_metrics(self):
        """Update performance tracking metrics"""
        current_portfolio_value = self.portfolio_value
        
        # Add current positions value
        for symbol, position in self.positions.items():
            if symbol in self.market_data:
                current_price = self.market_data[symbol]['current_price']
                current_portfolio_value += position['quantity'] * current_price
        
        self.current_portfolio_value = current_portfolio_value
    
    def log_portfolio_status(self):
        """Log current portfolio status"""
        win_rate = (self.winning_trades / max(self.total_trades, 1)) * 100
        initial_balance = self.config['paper_trading']['initial_balance']
        total_return = ((self.current_portfolio_value - initial_balance) / initial_balance) * 100
        
        self.logger.info("=" * 50)
        self.logger.info("PORTFOLIO STATUS")
        self.logger.info(f"Initial Balance: £{initial_balance:.2f}")
        self.logger.info(f"Current Value: £{self.current_portfolio_value:.2f}")
        self.logger.info(f"Total Return: {total_return:.2f}%")
        self.logger.info(f"Total Trades: {self.total_trades}")
        self.logger.info(f"Win Rate: {win_rate:.1f}%")
        self.logger.info(f"Total Profit: £{self.total_profit:.2f}")
        self.logger.info("=" * 50)

if __name__ == "__main__":
    bot = CryptoTradingBot()
    asyncio.run(bot.run())
'''

# Save the main bot code
with open('crypto_bot.py', 'w') as f:
    f.write(main_bot_code)

print("✅ Created crypto_bot.py - Main trading bot implementation")
print(f"📄 File size: {len(main_bot_code)} characters")