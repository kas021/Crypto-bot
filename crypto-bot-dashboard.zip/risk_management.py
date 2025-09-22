"""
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
