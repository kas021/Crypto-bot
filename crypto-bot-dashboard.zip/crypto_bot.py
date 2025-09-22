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
        cursor.execute("""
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
        """)

        # Create market_data table
        cursor.execute("""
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
        """)

        conn.commit()
        conn.close()

if __name__ == "__main__":
    bot = CryptoTradingBot()
    print("Bot initialized successfully!")
