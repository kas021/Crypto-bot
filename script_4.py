# Create the technical indicators module
indicators_code = '''"""
Technical Indicators Module
Calculates various technical indicators for trading strategies
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
import logging

class TechnicalIndicators:
    """
    Class containing methods to calculate various technical indicators
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_all(self, price_history: List[float], volume_history: Optional[List[float]] = None) -> Dict:
        """
        Calculate all technical indicators and return as dictionary
        """
        if len(price_history) < 2:
            return {}
        
        try:
            prices = np.array(price_history)
            volumes = np.array(volume_history) if volume_history else None
            
            indicators = {}
            
            # Moving Averages
            if len(prices) >= 5:
                indicators['sma_5'] = self.sma(prices, 5)
                indicators['ema_5'] = self.ema(prices, 5)
            
            if len(prices) >= 10:
                indicators['sma_10'] = self.sma(prices, 10)
                indicators['ema_10'] = self.ema(prices, 10)
            
            if len(prices) >= 20:
                indicators['sma_20'] = self.sma(prices, 20)
                indicators['ema_20'] = self.ema(prices, 20)
                
                # Bollinger Bands
                bb_upper, bb_middle, bb_lower = self.bollinger_bands(prices, 20, 2)
                indicators['bb_upper'] = bb_upper
                indicators['bb_middle'] = bb_middle
                indicators['bb_lower'] = bb_lower
            
            if len(prices) >= 50:
                indicators['sma_50'] = self.sma(prices, 50)
                indicators['ema_50'] = self.ema(prices, 50)
            
            if len(prices) >= 200:
                indicators['sma_200'] = self.sma(prices, 200)
                indicators['ema_200'] = self.ema(prices, 200)
            
            # Momentum Indicators
            if len(prices) >= 14:
                indicators['rsi'] = self.rsi(prices, 14)
            
            if len(prices) >= 26:
                macd_line, macd_signal, macd_histogram = self.macd(prices)
                indicators['macd_line'] = macd_line
                indicators['macd_signal'] = macd_signal
                indicators['macd_histogram'] = macd_histogram
            
            # Volatility Indicators
            if len(prices) >= 10:
                indicators['atr'] = self.atr(prices, 14)
                indicators['volatility'] = self.volatility(prices, 20)
            
            # Volume Indicators (if volume data available)
            if volumes is not None and len(volumes) >= 20:
                indicators['volume_sma'] = self.sma(volumes, 20)
                indicators['volume_ratio'] = volumes[-1] / self.sma(volumes, 20) if self.sma(volumes, 20) > 0 else 0
                indicators['obv'] = self.obv(prices, volumes)
                indicators['vwap'] = self.vwap(prices, volumes)
            
            # Trend Indicators
            if len(prices) >= 20:
                indicators['adx'] = self.adx(prices, 14)
            
            # Support/Resistance
            if len(prices) >= 20:
                support, resistance = self.support_resistance(prices, 20)
                indicators['support'] = support
                indicators['resistance'] = resistance
            
            return indicators
            
        except Exception as e:
            self.logger.error(f"Error calculating indicators: {e}")
            return {}
    
    def sma(self, prices: np.ndarray, period: int) -> float:
        """Simple Moving Average"""
        if len(prices) < period:
            return prices[-1] if len(prices) > 0 else 0
        return np.mean(prices[-period:])
    
    def ema(self, prices: np.ndarray, period: int, alpha: Optional[float] = None) -> float:
        """Exponential Moving Average"""
        if len(prices) < period:
            return prices[-1] if len(prices) > 0 else 0
        
        if alpha is None:
            alpha = 2.0 / (period + 1.0)
        
        # Calculate EMA using pandas for efficiency
        df = pd.DataFrame(prices)
        ema_values = df.ewm(alpha=alpha, adjust=False).mean()
        return ema_values.iloc[-1, 0]
    
    def rsi(self, prices: np.ndarray, period: int = 14) -> float:
        """Relative Strength Index"""
        if len(prices) <= period:
            return 50.0  # Neutral RSI
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100.0 - (100.0 / (1.0 + rs))
        return rsi
    
    def macd(self, prices: np.ndarray, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[float, float, float]:
        """Moving Average Convergence Divergence"""
        if len(prices) < slow:
            return 0.0, 0.0, 0.0
        
        ema_fast = self.ema(prices, fast)
        ema_slow = self.ema(prices, slow)
        macd_line = ema_fast - ema_slow
        
        # Calculate MACD signal line (EMA of MACD line)
        if len(prices) >= slow + signal:
            # For simplicity, use a basic signal calculation
            macd_signal = macd_line * 0.2 + (macd_line * 0.8)  # Simplified
        else:
            macd_signal = 0.0
        
        macd_histogram = macd_line - macd_signal
        
        return macd_line, macd_signal, macd_histogram
    
    def bollinger_bands(self, prices: np.ndarray, period: int = 20, std_dev: float = 2) -> Tuple[float, float, float]:
        """Bollinger Bands"""
        if len(prices) < period:
            current_price = prices[-1] if len(prices) > 0 else 0
            return current_price, current_price, current_price
        
        sma_value = self.sma(prices, period)
        std = np.std(prices[-period:])
        
        upper_band = sma_value + (std * std_dev)
        middle_band = sma_value
        lower_band = sma_value - (std * std_dev)
        
        return upper_band, middle_band, lower_band
    
    def atr(self, prices: np.ndarray, period: int = 14) -> float:
        """Average True Range"""
        if len(prices) < 2:
            return 0.0
        
        # Simplified ATR calculation using price changes
        price_changes = np.abs(np.diff(prices))
        if len(price_changes) >= period:
            return np.mean(price_changes[-period:])
        else:
            return np.mean(price_changes)
    
    def volatility(self, prices: np.ndarray, period: int = 20) -> float:
        """Price Volatility (Standard Deviation)"""
        if len(prices) < period:
            return 0.0
        
        returns = np.diff(np.log(prices[-period:]))
        return np.std(returns) if len(returns) > 0 else 0.0
    
    def obv(self, prices: np.ndarray, volumes: np.ndarray) -> float:
        """On-Balance Volume"""
        if len(prices) != len(volumes) or len(prices) < 2:
            return 0.0
        
        price_changes = np.diff(prices)
        obv_values = []
        current_obv = 0
        
        for i, change in enumerate(price_changes):
            if change > 0:
                current_obv += volumes[i + 1]
            elif change < 0:
                current_obv -= volumes[i + 1]
            obv_values.append(current_obv)
        
        return obv_values[-1] if obv_values else 0.0
    
    def vwap(self, prices: np.ndarray, volumes: np.ndarray) -> float:
        """Volume Weighted Average Price"""
        if len(prices) != len(volumes) or len(prices) == 0:
            return prices[-1] if len(prices) > 0 else 0.0
        
        total_volume = np.sum(volumes)
        if total_volume == 0:
            return prices[-1]
        
        weighted_prices = prices * volumes
        return np.sum(weighted_prices) / total_volume
    
    def adx(self, prices: np.ndarray, period: int = 14) -> float:
        """Average Directional Index (Trend Strength)"""
        if len(prices) < period + 1:
            return 0.0
        
        # Simplified ADX calculation
        price_changes = np.abs(np.diff(prices))
        if len(price_changes) >= period:
            trend_strength = np.mean(price_changes[-period:]) / np.mean(prices[-period:])
            return min(100.0, trend_strength * 1000)  # Scale to 0-100
        return 0.0
    
    def support_resistance(self, prices: np.ndarray, period: int = 20) -> Tuple[float, float]:
        """Calculate Support and Resistance levels"""
        if len(prices) < period:
            current_price = prices[-1] if len(prices) > 0 else 0
            return current_price, current_price
        
        recent_prices = prices[-period:]
        support = np.min(recent_prices)
        resistance = np.max(recent_prices)
        
        return support, resistance
    
    def stochastic(self, prices: np.ndarray, period: int = 14) -> Tuple[float, float]:
        """Stochastic Oscillator"""
        if len(prices) < period:
            return 50.0, 50.0  # Neutral values
        
        recent_prices = prices[-period:]
        lowest_low = np.min(recent_prices)
        highest_high = np.max(recent_prices)
        current_price = prices[-1]
        
        if highest_high == lowest_low:
            k_percent = 50.0
        else:
            k_percent = 100 * ((current_price - lowest_low) / (highest_high - lowest_low))
        
        # Simplified D% calculation
        d_percent = k_percent * 0.7 + 50 * 0.3  # Simple smoothing
        
        return k_percent, d_percent
    
    def williams_r(self, prices: np.ndarray, period: int = 14) -> float:
        """Williams %R"""
        if len(prices) < period:
            return -50.0  # Neutral value
        
        recent_prices = prices[-period:]
        highest_high = np.max(recent_prices)
        lowest_low = np.min(recent_prices)
        current_price = prices[-1]
        
        if highest_high == lowest_low:
            return -50.0
        
        williams_r = -100 * ((highest_high - current_price) / (highest_high - lowest_low))
        return williams_r
    
    def momentum(self, prices: np.ndarray, period: int = 10) -> float:
        """Price Momentum"""
        if len(prices) <= period:
            return 0.0
        
        current_price = prices[-1]
        past_price = prices[-(period + 1)]
        
        if past_price == 0:
            return 0.0
        
        return (current_price - past_price) / past_price * 100
    
    def price_channel(self, prices: np.ndarray, period: int = 20) -> Tuple[float, float, float]:
        """Price Channel (Donchian Channel)"""
        if len(prices) < period:
            current_price = prices[-1] if len(prices) > 0 else 0
            return current_price, current_price, current_price
        
        recent_prices = prices[-period:]
        upper_channel = np.max(recent_prices)
        lower_channel = np.min(recent_prices)
        middle_channel = (upper_channel + lower_channel) / 2
        
        return upper_channel, middle_channel, lower_channel

    def get_signal_summary(self, indicators: Dict) -> Dict:
        """
        Provide a summary of bullish/bearish signals from indicators
        """
        signals = {
            'bullish': 0,
            'bearish': 0,
            'neutral': 0,
            'details': []
        }
        
        try:
            # RSI signals
            rsi = indicators.get('rsi', 50)
            if rsi < 30:
                signals['bullish'] += 1
                signals['details'].append("RSI oversold (bullish)")
            elif rsi > 70:
                signals['bearish'] += 1
                signals['details'].append("RSI overbought (bearish)")
            else:
                signals['neutral'] += 1
            
            # MACD signals
            macd_line = indicators.get('macd_line', 0)
            macd_signal = indicators.get('macd_signal', 0)
            if macd_line > macd_signal and macd_line > 0:
                signals['bullish'] += 1
                signals['details'].append("MACD bullish")
            elif macd_line < macd_signal and macd_line < 0:
                signals['bearish'] += 1
                signals['details'].append("MACD bearish")
            else:
                signals['neutral'] += 1
            
            # Bollinger Bands signals
            bb_upper = indicators.get('bb_upper')
            bb_lower = indicators.get('bb_lower')
            if bb_upper and bb_lower:
                current_price = indicators.get('current_price', 0)
                if current_price <= bb_lower:
                    signals['bullish'] += 1
                    signals['details'].append("Price at lower Bollinger Band")
                elif current_price >= bb_upper:
                    signals['bearish'] += 1
                    signals['details'].append("Price at upper Bollinger Band")
                else:
                    signals['neutral'] += 1
            
            # Moving average trends
            ema_20 = indicators.get('ema_20')
            ema_50 = indicators.get('ema_50')
            if ema_20 and ema_50:
                if ema_20 > ema_50:
                    signals['bullish'] += 1
                    signals['details'].append("EMA20 above EMA50")
                else:
                    signals['bearish'] += 1
                    signals['details'].append("EMA20 below EMA50")
            
            return signals
            
        except Exception as e:
            self.logger.error(f"Error in signal summary: {e}")
            return signals
'''

# Save the indicators file
with open('indicators.py', 'w') as f:
    f.write(indicators_code)

print("✅ Created indicators.py - Technical indicators module")
print(f"📄 File size: {len(indicators_code)} characters")

# Create the risk management module
risk_management_code = '''"""
Risk Management Module
Handles position sizing, stop losses, take profits, and portfolio risk
"""

import logging
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

class RiskManager:
    """
    Handles all risk management aspects of trading
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.daily_loss = 0.0
        self.day_start = datetime.now().date()
        
    def should_execute_trade(self, signal: dict, positions: dict, portfolio_value: float) -> bool:
        """
        Determine if a trade should be executed based on risk parameters
        """
        try:
            # Check daily loss limit
            if self.is_daily_loss_exceeded():
                self.logger.warning("Daily loss limit exceeded, blocking trade")
                return False
            
            # Check maximum concurrent trades
            active_positions = len(positions)
            max_concurrent = self.config['bot']['max_concurrent_trades']
            if active_positions >= max_concurrent and signal['action'] == 'BUY':
                self.logger.warning(f"Maximum concurrent trades ({max_concurrent}) reached")
                return False
            
            # Check confidence threshold
            if signal.get('confidence', 0) < 0.3:
                self.logger.debug(f"Signal confidence too low: {signal.get('confidence', 0)}")
                return False
            
            # Check portfolio risk
            if self.calculate_portfolio_risk(positions, portfolio_value) > self.config['risk_management']['max_portfolio_risk']:
                self.logger.warning("Portfolio risk too high, blocking trade")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error in risk assessment: {e}")
            return False
    
    def calculate_position_size(self, portfolio_value: float, price: float, confidence: float = 0.5) -> float:
        """
        Calculate appropriate position size based on risk management rules
        """
        try:
            max_position_percentage = self.config['risk_management']['max_position_size']
            
            # Adjust position size based on confidence
            confidence_multiplier = min(1.0, max(0.1, confidence))
            adjusted_percentage = max_position_percentage * confidence_multiplier
            
            # Calculate maximum position value
            max_position_value = portfolio_value * adjusted_percentage
            
            # Calculate quantity
            quantity = max_position_value / price if price > 0 else 0
            
            # Ensure minimum trade size
            min_trade_value = 5.0  # Minimum £5 trade
            if quantity * price < min_trade_value:
                quantity = min_trade_value / price if price > 0 else 0
            
            self.logger.debug(f"Calculated position size: {quantity:.6f} (£{quantity * price:.2f})")
            return quantity
            
        except Exception as e:
            self.logger.error(f"Error calculating position size: {e}")
            return 0.0
    
    def calculate_stop_loss(self, entry_price: float, position_type: str) -> float:
        """
        Calculate stop loss price
        """
        stop_loss_percentage = self.config['risk_management']['stop_loss_percentage']
        
        if position_type.upper() == 'BUY':
            return entry_price * (1 - stop_loss_percentage)
        else:  # SELL position
            return entry_price * (1 + stop_loss_percentage)
    
    def calculate_take_profit(self, entry_price: float, position_type: str) -> float:
        """
        Calculate take profit price
        """
        take_profit_percentage = self.config['risk_management']['take_profit_percentage']
        
        if position_type.upper() == 'BUY':
            return entry_price * (1 + take_profit_percentage)
        else:  # SELL position
            return entry_price * (1 - take_profit_percentage)
    
    def is_daily_loss_exceeded(self) -> bool:
        """
        Check if daily loss limit has been exceeded
        """
        current_date = datetime.now().date()
        
        # Reset daily loss if new day
        if current_date != self.day_start:
            self.daily_loss = 0.0
            self.day_start = current_date
        
        max_daily_loss = self.config['risk_management']['max_daily_loss']
        return abs(self.daily_loss) >= max_daily_loss
    
    def update_daily_loss(self, profit_loss: float):
        """
        Update daily loss tracking
        """
        if profit_loss < 0:
            self.daily_loss += abs(profit_loss)
    
    def calculate_portfolio_risk(self, positions: dict, portfolio_value: float) -> float:
        """
        Calculate current portfolio risk exposure
        """
        try:
            if not positions or portfolio_value <= 0:
                return 0.0
            
            total_position_value = 0.0
            
            # This would need current market prices to be accurate
            # For now, estimate based on position values
            for symbol, position in positions.items():
                # Simplified risk calculation
                position_value = position.get('quantity', 0) * position.get('avg_price', 0)
                total_position_value += position_value
            
            risk_ratio = total_position_value / portfolio_value
            return min(1.0, risk_ratio)
            
        except Exception as e:
            self.logger.error(f"Error calculating portfolio risk: {e}")
            return 1.0  # Conservative assumption
    
    def should_close_position(self, position: dict, current_price: float, market_data: dict) -> Tuple[bool, str]:
        """
        Determine if a position should be closed based on stop loss or take profit
        """
        try:
            entry_price = position.get('avg_price', 0)
            quantity = position.get('quantity', 0)
            
            if entry_price <= 0 or quantity <= 0:
                return False, "Invalid position data"
            
            # Calculate stop loss and take profit levels
            stop_loss = self.calculate_stop_loss(entry_price, 'BUY')  # Assuming long positions
            take_profit = self.calculate_take_profit(entry_price, 'BUY')
            
            # Check stop loss
            if current_price <= stop_loss:
                return True, f"Stop loss triggered at {current_price:.2f} (entry: {entry_price:.2f})"
            
            # Check take profit
            if current_price >= take_profit:
                return True, f"Take profit triggered at {current_price:.2f} (entry: {entry_price:.2f})"
            
            # Check for trailing stop (optional)
            if self.config['risk_management'].get('trailing_stop_enabled', False):
                trailing_stop_percentage = self.config['risk_management'].get('trailing_stop_percentage', 0.05)
                highest_price = position.get('highest_price', entry_price)
                
                # Update highest price if current price is higher
                if current_price > highest_price:
                    position['highest_price'] = current_price
                    highest_price = current_price
                
                trailing_stop = highest_price * (1 - trailing_stop_percentage)
                if current_price <= trailing_stop:
                    return True, f"Trailing stop triggered at {current_price:.2f} (highest: {highest_price:.2f})"
            
            return False, "No exit condition met"
            
        except Exception as e:
            self.logger.error(f"Error checking position exit conditions: {e}")
            return False, f"Error: {e}"
    
    def get_risk_metrics(self, positions: dict, portfolio_value: float, trades_history: list) -> dict:
        """
        Calculate and return various risk metrics
        """
        try:
            metrics = {
                'portfolio_value': portfolio_value,
                'positions_count': len(positions),
                'portfolio_risk': self.calculate_portfolio_risk(positions, portfolio_value),
                'daily_loss': self.daily_loss,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0,
                'win_rate': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'profit_factor': 0.0
            }
            
            if trades_history:
                profits = [trade.get('profit_loss', 0) for trade in trades_history]
                winning_trades = [p for p in profits if p > 0]
                losing_trades = [p for p in profits if p < 0]
                
                # Win rate
                metrics['win_rate'] = len(winning_trades) / len(profits) * 100 if profits else 0
                
                # Average win/loss
                metrics['avg_win'] = np.mean(winning_trades) if winning_trades else 0
                metrics['avg_loss'] = abs(np.mean(losing_trades)) if losing_trades else 0
                
                # Profit factor
                total_wins = sum(winning_trades) if winning_trades else 0
                total_losses = abs(sum(losing_trades)) if losing_trades else 1
                metrics['profit_factor'] = total_wins / total_losses if total_losses > 0 else 0
                
                # Sharpe ratio (simplified)
                if len(profits) > 1:
                    avg_return = np.mean(profits)
                    std_return = np.std(profits)
                    metrics['sharpe_ratio'] = avg_return / std_return if std_return > 0 else 0
                
                # Max drawdown (simplified)
                cumulative_returns = np.cumsum(profits)
                running_max = np.maximum.accumulate(cumulative_returns)
                drawdowns = (cumulative_returns - running_max) / running_max
                metrics['max_drawdown'] = abs(np.min(drawdowns)) * 100 if len(drawdowns) > 0 else 0
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error calculating risk metrics: {e}")
            return {'error': str(e)}
    
    def log_risk_status(self, positions: dict, portfolio_value: float):
        """
        Log current risk status
        """
        try:
            portfolio_risk = self.calculate_portfolio_risk(positions, portfolio_value)
            max_risk = self.config['risk_management']['max_portfolio_risk']
            
            self.logger.info("=" * 40)
            self.logger.info("RISK MANAGEMENT STATUS")
            self.logger.info(f"Portfolio Risk: {portfolio_risk:.1%} / {max_risk:.1%}")
            self.logger.info(f"Active Positions: {len(positions)}")
            self.logger.info(f"Daily Loss: £{self.daily_loss:.2f}")
            self.logger.info(f"Daily Loss Limit: £{self.config['risk_management']['max_daily_loss']:.2f}")
            self.logger.info("=" * 40)
            
        except Exception as e:
            self.logger.error(f"Error logging risk status: {e}")
'''

# Save the risk management file
with open('risk_management.py', 'w') as f:
    f.write(risk_management_code)

print("✅ Created risk_management.py - Risk management module")
print(f"📄 File size: {len(risk_management_code)} characters")