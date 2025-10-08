<div align="center">
  <img src="icon.png" alt="Crypto Trading Bot Icon" width="200"/>
</div>

# 🤖 Advanced Crypto Trading Bot for Raspberry Pi
A sophisticated cryptocurrency trading bot designed to run 24/7 on Raspberry Pi 4. Features multiple trading strategies, real-time market analysis, comprehensive risk management, and a beautiful web dashboard.

## 🌟 Features

### Trading Strategies
- **Momentum Trading**: Captures trends using RSI, MACD, and EMA indicators
- **Mean Reversion**: Trades on price deviations using Bollinger Bands
- **Volume Breakout**: Identifies early momentum with volume analysis
- **Multi-Strategy Execution**: Run multiple strategies simultaneously

### Risk Management
- **Position Sizing**: Dynamic position sizing based on confidence
- **Stop Loss & Take Profit**: Automated exit strategies
- **Daily Loss Limits**: Prevents excessive losses
- **Portfolio Risk Controls**: Maximum exposure limits

### Real-Time Data
- **Multiple Data Sources**: CoinGecko, Binance, Coinbase APIs
- **WebSocket Feeds**: Real-time price updates
- **Technical Indicators**: 20+ indicators including RSI, MACD, Bollinger Bands
- **Market Sentiment**: Volume and momentum analysis

### Web Dashboard
- **Real-Time Monitoring**: Live portfolio and trade tracking
- **Performance Metrics**: Win rate, profit factor, Sharpe ratio
- **Interactive Charts**: Market data visualization
- **Mobile Responsive**: Monitor from any device

### Paper Trading
- **Risk-Free Testing**: Start with virtual £100
- **Realistic Simulation**: Full order execution simulation
- **Performance Tracking**: Comprehensive trade history
- **Strategy Optimization**: Test before going live

## 🛠️ Hardware Requirements

### Recommended Setup
```
Raspberry Pi 4 Model B (4GB+ RAM recommended)
MicroSD Card (32GB+ Class 10)
Reliable Power Supply (5V/3A)
Cooling Solution (heatsinks/fan recommended)
Ethernet Connection (WiFi supported but wired preferred)
```

### Minimum Requirements
- Raspberry Pi 3B+ or newer
- 2GB RAM
- 16GB storage
- Stable internet connection

## 🚀 Quick Start

### 1. Installation
```bash
# Clone the repository
git clone https://github.com/kas021/Crypto-bot.git
cd Crypto-bot

# Install system dependencies
sudo apt-get update
sudo apt-get install python3-pip python3-venv

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configuration
```bash
# Copy example configuration
cp config.example.py config.py

# Edit configuration file
nano config.py
```

Update the following settings:
- API keys (if using live trading)
- Trading pairs
- Risk parameters
- Strategy selection

### 3. Run in Paper Trading Mode
```bash
# Start the bot
python main.py --mode paper

# Access web dashboard
# Open browser to http://raspberry-pi-ip:5000
```

## 📊 Trading Strategies

### Momentum Strategy
Identifies and follows strong market trends using:
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- EMA (Exponential Moving Average)

**Configuration:**
```python
MOMENTUM_CONFIG = {
    'rsi_period': 14,
    'rsi_overbought': 70,
    'rsi_oversold': 30,
    'macd_fast': 12,
    'macd_slow': 26,
    'macd_signal': 9
}
```

### Mean Reversion Strategy
Trades on temporary price deviations:
- Bollinger Bands
- Standard deviation analysis
- Support/resistance levels

**Configuration:**
```python
MEAN_REVERSION_CONFIG = {
    'bb_period': 20,
    'bb_std': 2,
    'entry_threshold': 0.02,
    'exit_threshold': 0.01
}
```

### Volume Breakout Strategy
Captures momentum shifts:
- Volume spike detection
- Price breakout confirmation
- Trend strength analysis

**Configuration:**
```python
VOLUME_BREAKOUT_CONFIG = {
    'volume_threshold': 1.5,
    'price_change_threshold': 0.02,
    'confirmation_candles': 2
}
```

## ⚠️ Risk Management

### Position Sizing
```python
# Dynamic position sizing based on confidence
position_size = account_balance * risk_percentage * confidence_score
```

### Stop Loss & Take Profit
- **Stop Loss**: Automatic exit at predefined loss level
- **Trailing Stop**: Follows price to lock in profits
- **Take Profit**: Multiple levels for scaling out

### Daily Loss Limits
```python
RISK_CONFIG = {
    'max_daily_loss': 0.05,  # 5% max daily loss
    'max_position_size': 0.1,  # 10% per position
    'max_open_positions': 5,
    'stop_loss_percentage': 0.02,
    'take_profit_percentage': 0.04
}
```

## 📊 Performance Monitoring

### Key Metrics
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Gross profit / Gross loss
- **Sharpe Ratio**: Risk-adjusted return
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Average Trade Duration**: Time in market

### Dashboard Features
- Real-time portfolio value
- Open positions tracking
- Trade history with P&L
- Performance charts
- Market data visualization

## 📦 Project Structure
```
Crypto-bot/
├── main.py              # Entry point
├── config.py            # Configuration
├── requirements.txt     # Dependencies
├── strategies/          # Trading strategies
│   ├── momentum.py
│   ├── mean_reversion.py
│   └── volume_breakout.py
├── indicators/          # Technical indicators
│   ├── rsi.py
│   ├── macd.py
│   └── bollinger.py
├── data/                # Data handlers
│   ├── coingecko.py
│   ├── binance.py
│   └── coinbase.py
├── risk/                # Risk management
│   ├── position_sizer.py
│   └── stop_loss.py
├── web/                 # Web dashboard
│   ├── app.py
│   └── templates/
└── tests/               # Unit tests
```

## 🔧 Configuration Options

### Trading Configuration
```python
# config.py

# Trading pairs
TRADING_PAIRS = ['BTC/USD', 'ETH/USD', 'BNB/USD']

# Strategy selection
ENABLED_STRATEGIES = ['momentum', 'mean_reversion']

# Data source
DATA_SOURCE = 'coingecko'  # or 'binance', 'coinbase'

# Update interval (seconds)
UPDATE_INTERVAL = 60

# Paper trading settings
PAPER_TRADING = {
    'initial_balance': 100,
    'currency': 'GBP',
    'commission': 0.001  # 0.1%
}
```

### Live Trading (Advanced)
```python
# NEVER commit API keys to git!
# Use environment variables or secure key management

API_CONFIG = {
    'exchange': 'binance',
    'api_key': os.environ.get('BINANCE_API_KEY'),
    'api_secret': os.environ.get('BINANCE_API_SECRET'),
    'testnet': True  # Start with testnet!
}
```

## 🐛 Troubleshooting

### Common Issues

**Bot not starting:**
```bash
# Check Python version (3.7+ required)
python3 --version

# Verify dependencies
pip list

# Check logs
tail -f logs/bot.log
```

**Connection errors:**
- Verify internet connection
- Check API rate limits
- Confirm API keys (for live trading)

**High CPU usage:**
- Increase update interval
- Reduce number of trading pairs
- Check for memory leaks

**Dashboard not loading:**
```bash
# Check if port 5000 is available
sudo netstat -tulpn | grep 5000

# Try different port
python main.py --port 5001
```

## 📚 Learning Resources

### Documentation
- [Installation Guide](docs/installation.md)
- [Configuration Guide](docs/configuration.md)
- [Strategy Development](docs/strategies.md)
- [API Reference](docs/api.md)

### Tutorials
- **Crypto Trading Basics**: Understanding markets
- **Technical Analysis**: Indicators and patterns
- **Python Trading**: Algorithmic trading tutorials
- **Market Psychology**: Understanding market behavior

### Recommended Reading
- "Technical Analysis of Financial Markets" by Murphy
- "Algorithmic Trading" by Narang
- "The Man Who Solved the Market" by Zuckerman

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Format code
black *.py

# Lint code
flake8 *.py
```

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- CoinGecko for free market data API
- Binance for WebSocket feeds
- TA-Lib for technical analysis functions
- Flask for the web interface
- Raspberry Pi Foundation for affordable computing

## 📞 Support

- **Issues**: GitHub Issues page
- **Discussions**: GitHub Discussions
- **Email**: support@crypto-bot.com
- **Documentation**: Wiki pages

---

**Happy Trading! 🚀📈**

*Remember: Only trade with money you can afford to lose. This bot is for educational purposes and should not be considered financial advice.*
