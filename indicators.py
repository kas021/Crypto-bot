"""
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
