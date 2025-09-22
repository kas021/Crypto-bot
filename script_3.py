# Create the trading strategies module
strategies_code = '''"""
Trading Strategies Module
Contains various trading strategies for the crypto bot
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import logging

class BaseStrategy(ABC):
    """Base class for all trading strategies"""
    
    def __init__(self, config: dict):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def analyze(self, market_data: dict, indicators: dict) -> dict:
        """Analyze market data and return trading signal"""
        pass
    
    def calculate_confidence(self, signals: list) -> float:
        """Calculate confidence score based on multiple signals"""
        if not signals:
            return 0.0
        return np.mean([abs(signal) for signal in signals])

class MomentumStrategy(BaseStrategy):
    """
    Momentum trading strategy based on RSI, MACD, and price trends
    Follows the principle that strong price movements tend to continue
    """
    
    def analyze(self, market_data: dict, indicators: dict) -> dict:
        """Analyze market data for momentum signals"""
        try:
            current_price = market_data.get('current_price', 0)
            price_history = market_data.get('price_history', [])
            volume_history = market_data.get('volume_history', [])
            
            if len(price_history) < 50:  # Need enough data
                return {'action': 'HOLD', 'confidence': 0, 'reason': 'Insufficient data'}
            
            # Get technical indicators
            rsi = indicators.get('rsi', 50)
            macd_line = indicators.get('macd_line', 0)
            macd_signal = indicators.get('macd_signal', 0)
            ema_20 = indicators.get('ema_20', current_price)
            ema_50 = indicators.get('ema_50', current_price)
            
            # Calculate price momentum
            price_change_1h = (current_price - price_history[-4]) / price_history[-4] if len(price_history) >= 4 else 0
            price_change_24h = (current_price - price_history[-96]) / price_history[-96] if len(price_history) >= 96 else 0
            
            # Volume momentum
            avg_volume = np.mean(volume_history[-20:]) if len(volume_history) >= 20 else 0
            current_volume = volume_history[-1] if volume_history else 0
            volume_surge = current_volume / avg_volume if avg_volume > 0 else 0
            
            signals = []
            reasons = []
            
            # RSI momentum signals
            if rsi > self.config['strategies']['momentum']['rsi_overbought']:
                if macd_line > macd_signal and price_change_1h > 0.01:
                    # Strong upward momentum despite overbought - trend continuation
                    signals.append(0.3)
                    reasons.append("RSI overbought but strong momentum")
                else:
                    signals.append(-0.7)
                    reasons.append("RSI overbought - potential reversal")
            elif rsi < self.config['strategies']['momentum']['rsi_oversold']:
                if macd_line < macd_signal and price_change_1h < -0.01:
                    # Strong downward momentum - wait for reversal
                    signals.append(-0.3)
                    reasons.append("RSI oversold but downward momentum")
                else:
                    signals.append(0.7)
                    reasons.append("RSI oversold - potential bounce")
            
            # MACD momentum signals
            if macd_line > macd_signal and macd_line > 0:
                signals.append(0.6)
                reasons.append("MACD bullish crossover")
            elif macd_line < macd_signal and macd_line < 0:
                signals.append(-0.6)
                reasons.append("MACD bearish crossover")
            
            # EMA trend signals
            if current_price > ema_20 > ema_50:
                signals.append(0.5)
                reasons.append("Price above EMAs - uptrend")
            elif current_price < ema_20 < ema_50:
                signals.append(-0.5)
                reasons.append("Price below EMAs - downtrend")
            
            # Price momentum signals
            if price_change_1h > 0.02 and price_change_24h > 0.05:
                signals.append(0.8)
                reasons.append("Strong positive momentum")
            elif price_change_1h < -0.02 and price_change_24h < -0.05:
                signals.append(-0.8)
                reasons.append("Strong negative momentum")
            
            # Volume confirmation
            if volume_surge > 1.5:
                if signals and signals[-1] > 0:
                    signals.append(0.4)
                    reasons.append("Volume surge confirms bullish momentum")
                elif signals and signals[-1] < 0:
                    signals.append(-0.4)
                    reasons.append("Volume surge confirms bearish momentum")
            
            # Calculate final signal
            avg_signal = np.mean(signals) if signals else 0
            confidence = self.calculate_confidence(signals)
            
            # Determine action
            action = 'HOLD'
            if avg_signal > 0.3 and confidence > self.config['strategies']['momentum']['confidence_threshold']:
                action = 'BUY'
            elif avg_signal < -0.3 and confidence > self.config['strategies']['momentum']['confidence_threshold']:
                action = 'SELL'
            
            return {
                'action': action,
                'confidence': confidence,
                'signal_strength': avg_signal,
                'reasons': reasons,
                'indicators': {
                    'rsi': rsi,
                    'macd_line': macd_line,
                    'macd_signal': macd_signal,
                    'volume_surge': volume_surge,
                    'price_change_1h': price_change_1h,
                    'price_change_24h': price_change_24h
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in momentum strategy analysis: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'reason': f'Error: {e}'}

class MeanReversionStrategy(BaseStrategy):
    """
    Mean reversion strategy using Bollinger Bands and RSI
    Assumes prices will revert to their mean over time
    """
    
    def analyze(self, market_data: dict, indicators: dict) -> dict:
        """Analyze market data for mean reversion signals"""
        try:
            current_price = market_data.get('current_price', 0)
            price_history = market_data.get('price_history', [])
            
            if len(price_history) < 30:
                return {'action': 'HOLD', 'confidence': 0, 'reason': 'Insufficient data'}
            
            # Get technical indicators
            bb_upper = indicators.get('bb_upper', current_price)
            bb_lower = indicators.get('bb_lower', current_price)
            bb_middle = indicators.get('bb_middle', current_price)
            rsi = indicators.get('rsi', 50)
            sma_20 = indicators.get('sma_20', current_price)
            
            # Calculate Bollinger Band position
            bb_position = (current_price - bb_lower) / (bb_upper - bb_lower) if bb_upper != bb_lower else 0.5
            
            # Distance from mean
            distance_from_mean = abs(current_price - sma_20) / sma_20 if sma_20 > 0 else 0
            
            signals = []
            reasons = []
            
            # Bollinger Band signals
            if bb_position > 0.9:  # Near upper band
                signals.append(-0.7)
                reasons.append("Price near upper Bollinger Band")
            elif bb_position < 0.1:  # Near lower band
                signals.append(0.7)
                reasons.append("Price near lower Bollinger Band")
            elif 0.4 <= bb_position <= 0.6:  # Near middle
                signals.append(0.0)
                reasons.append("Price near Bollinger Band middle")
            
            # RSI mean reversion signals
            if rsi > 75:
                signals.append(-0.6)
                reasons.append("RSI extremely overbought")
            elif rsi < 25:
                signals.append(0.6)
                reasons.append("RSI extremely oversold")
            elif 45 <= rsi <= 55:
                signals.append(0.0)
                reasons.append("RSI neutral")
            
            # Price distance from mean
            if distance_from_mean > 0.05:  # Price is far from mean
                if current_price > sma_20:
                    signals.append(-0.4)
                    reasons.append("Price significantly above mean")
                else:
                    signals.append(0.4)
                    reasons.append("Price significantly below mean")
            
            # Volatility consideration
            volatility = np.std(price_history[-20:]) / np.mean(price_history[-20:]) if len(price_history) >= 20 else 0
            if volatility > 0.1:  # High volatility - stronger mean reversion signals
                for i in range(len(signals)):
                    signals[i] *= 1.2
                reasons.append("High volatility strengthens signals")
            
            # Calculate final signal
            avg_signal = np.mean(signals) if signals else 0
            confidence = self.calculate_confidence(signals)
            
            # Determine action
            action = 'HOLD'
            threshold = self.config['strategies']['mean_reversion']['confidence_threshold']
            
            if avg_signal > 0.4 and confidence > threshold:
                action = 'BUY'
            elif avg_signal < -0.4 and confidence > threshold:
                action = 'SELL'
            
            return {
                'action': action,
                'confidence': confidence,
                'signal_strength': avg_signal,
                'reasons': reasons,
                'indicators': {
                    'bb_position': bb_position,
                    'rsi': rsi,
                    'distance_from_mean': distance_from_mean,
                    'volatility': volatility
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in mean reversion strategy analysis: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'reason': f'Error: {e}'}

class VolumeBreakoutStrategy(BaseStrategy):
    """
    Volume breakout strategy that identifies early momentum
    Focuses on volume spikes with price movement
    """
    
    def analyze(self, market_data: dict, indicators: dict) -> dict:
        """Analyze market data for volume breakout signals"""
        try:
            current_price = market_data.get('current_price', 0)
            price_history = market_data.get('price_history', [])
            volume_history = market_data.get('volume_history', [])
            
            if len(volume_history) < 20 or len(price_history) < 20:
                return {'action': 'HOLD', 'confidence': 0, 'reason': 'Insufficient data'}
            
            # Volume analysis
            current_volume = volume_history[-1]
            avg_volume_5 = np.mean(volume_history[-5:])
            avg_volume_20 = np.mean(volume_history[-20:])
            volume_ratio = current_volume / avg_volume_20 if avg_volume_20 > 0 else 0
            
            # Price change analysis
            price_change_1period = (current_price - price_history[-2]) / price_history[-2] if len(price_history) >= 2 else 0
            price_change_5period = (current_price - price_history[-6]) / price_history[-6] if len(price_history) >= 6 else 0
            
            # Support/Resistance levels (simplified)
            recent_high = max(price_history[-20:]) if len(price_history) >= 20 else current_price
            recent_low = min(price_history[-20:]) if len(price_history) >= 20 else current_price
            
            signals = []
            reasons = []
            
            # Volume spike detection
            volume_threshold = self.config['strategies']['volume_breakout']['volume_threshold']
            if volume_ratio > volume_threshold:
                # Volume spike detected
                if abs(price_change_1period) > 0.005:  # Price moving with volume
                    if price_change_1period > 0:
                        signals.append(0.8)
                        reasons.append(f"Bullish volume breakout ({volume_ratio:.1f}x volume)")
                    else:
                        signals.append(-0.8)
                        reasons.append(f"Bearish volume breakdown ({volume_ratio:.1f}x volume)")
                else:
                    # Volume without price movement - accumulation/distribution
                    signals.append(0.3 if avg_volume_5 > avg_volume_20 else -0.3)
                    reasons.append("Volume accumulation detected")
            
            # Breakout confirmation
            price_change_threshold = self.config['strategies']['volume_breakout']['price_change_threshold']
            if current_price > recent_high * (1 + price_change_threshold):
                if volume_ratio > 1.2:
                    signals.append(0.9)
                    reasons.append("Upside breakout with volume")
                else:
                    signals.append(0.3)
                    reasons.append("Upside breakout without volume confirmation")
            elif current_price < recent_low * (1 - price_change_threshold):
                if volume_ratio > 1.2:
                    signals.append(-0.9)
                    reasons.append("Downside breakdown with volume")
                else:
                    signals.append(-0.3)
                    reasons.append("Downside breakdown without volume confirmation")
            
            # Early momentum detection
            if abs(price_change_5period) > 0.03 and volume_ratio > 1.5:
                # Strong price movement with volume - could be start of trend
                direction = 1 if price_change_5period > 0 else -1
                signals.append(0.6 * direction)
                reasons.append("Early momentum detected")
            
            # Volume trend analysis
            volume_trend = (avg_volume_5 - avg_volume_20) / avg_volume_20 if avg_volume_20 > 0 else 0
            if volume_trend > 0.2:  # Increasing volume trend
                signals.append(0.2)
                reasons.append("Increasing volume trend")
            elif volume_trend < -0.2:  # Decreasing volume trend
                signals.append(-0.2)
                reasons.append("Decreasing volume trend")
            
            # Calculate final signal
            avg_signal = np.mean(signals) if signals else 0
            confidence = self.calculate_confidence(signals)
            
            # Determine action
            action = 'HOLD'
            threshold = self.config['strategies']['volume_breakout']['confidence_threshold']
            
            if avg_signal > 0.5 and confidence > threshold:
                action = 'BUY'
            elif avg_signal < -0.5 and confidence > threshold:
                action = 'SELL'
            
            return {
                'action': action,
                'confidence': confidence,
                'signal_strength': avg_signal,
                'reasons': reasons,
                'indicators': {
                    'volume_ratio': volume_ratio,
                    'price_change_1period': price_change_1period,
                    'price_change_5period': price_change_5period,
                    'volume_trend': volume_trend,
                    'recent_high': recent_high,
                    'recent_low': recent_low
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in volume breakout strategy analysis: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'reason': f'Error: {e}'}
'''

# Save the strategies file
with open('strategies.py', 'w') as f:
    f.write(strategies_code)

print("✅ Created strategies.py - Trading strategies module")
print(f"📄 File size: {len(strategies_code)} characters")
print("📊 Strategies included: Momentum, Mean Reversion, Volume Breakout")