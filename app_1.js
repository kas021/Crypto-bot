// Global state management
const state = {
    botStatus: {
        is_running: true,
        uptime: "2d 14h 23m",
        last_update: new Date().toISOString()
    },
    portfolio: {
        current_value: 127.50,
        starting_balance: 100.00,
        total_return: 27.5,
        daily_pnl: 2.15,
        cash_balance: 45.20,
        positions_value: 82.30
    },
    performance_metrics: {
        total_trades: 95,
        winning_trades: 65,
        win_rate: 68.4,
        profit_factor: 2.3,
        max_drawdown: -5.2,
        sharpe_ratio: 1.8,
        avg_trade: 0.29
    },
    portfolio_history: [
        {date: "2025-01-01", value: 100.0},
        {date: "2025-01-05", value: 103.2},
        {date: "2025-01-10", value: 108.5},
        {date: "2025-01-15", value: 115.3},
        {date: "2025-01-20", value: 127.5}
    ],
    strategies: {
        momentum: {
            enabled: true,
            return: 15.2,
            trades: 45,
            win_rate: 68,
            settings: {
                rsi_period: 14,
                rsi_overbought: 70,
                rsi_oversold: 30,
                confidence_threshold: 0.6
            }
        },
        mean_reversion: {
            enabled: true,
            return: 8.7,
            trades: 32,
            win_rate: 72,
            settings: {
                bollinger_period: 20,
                bollinger_std: 2,
                confidence_threshold: 0.5
            }
        },
        volume_breakout: {
            enabled: true,
            return: 3.6,
            trades: 18,
            win_rate: 58,
            settings: {
                volume_threshold: 2.0,
                price_change_threshold: 0.02,
                confidence_threshold: 0.7
            }
        }
    },
    recent_trades: [
        {id: 1, timestamp: "2025-01-20T10:15:00Z", symbol: "BTCGBP", side: "BUY", quantity: 0.001754, price: 28500, pnl: 2.45, strategy: "momentum"},
        {id: 2, timestamp: "2025-01-20T09:45:00Z", symbol: "ETHGBP", side: "SELL", quantity: 0.027027, price: 1850, pnl: 1.89, strategy: "mean_reversion"},
        {id: 3, timestamp: "2025-01-20T09:20:00Z", symbol: "SOLGBP", side: "BUY", quantity: 0.526316, price: 95, pnl: -0.75, strategy: "volume_breakout"},
        {id: 4, timestamp: "2025-01-20T08:55:00Z", symbol: "ADAGBP", side: "SELL", quantity: 111.111, price: 0.45, pnl: 3.21, strategy: "momentum"}
    ],
    market_data: {
        BTCGBP: {price: 28650, change_24h: 2.3, volume: 1250000},
        ETHGBP: {price: 1872, change_24h: -1.1, volume: 890000},
        SOLGBP: {price: 97.5, change_24h: 4.2, volume: 450000},
        ADAGBP: {price: 0.468, change_24h: 1.8, volume: 320000}
    },
    current_positions: {
        BTCGBP: {quantity: 0.001754, avg_price: 28500, current_value: 50.25, pnl: 2.45},
        SOLGBP: {quantity: 0.526316, current_value: 32.05, avg_price: 95, pnl: -0.75}
    },
    risk_metrics: {
        portfolio_risk: {current: 12, max: 15},
        daily_loss: {current: 0.8, max: 2.0},
        position_count: {current: 2, max: 3},
        max_position_size: 0.1,
        stop_loss_percentage: 0.05,
        take_profit_percentage: 0.15
    }
};

// Chart instances
let portfolioChart = null;
let strategyChart = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    updateCurrentTime();
    startRealTimeUpdates();
});

function initializeApp() {
    // Initialize all views
    updateDashboard();
    updateStrategyView();
    updateRiskView();
    updateSettingsView();
    
    // Initialize charts
    initializePortfolioChart();
    initializeStrategyChart();
    
    // Set default active tab
    switchTab('dashboard');
}

function setupEventListeners() {
    // Tab navigation - Fixed implementation
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const tabName = this.dataset.tab;
            switchTab(tabName);
        });
    });

    // Strategy toggles
    const momentumToggle = document.getElementById('momentum-toggle');
    if (momentumToggle) {
        momentumToggle.addEventListener('change', function() {
            state.strategies.momentum.enabled = this.checked;
            updateStrategyChart();
        });
    }

    const meanReversionToggle = document.getElementById('mean-reversion-toggle');
    if (meanReversionToggle) {
        meanReversionToggle.addEventListener('change', function() {
            state.strategies.mean_reversion.enabled = this.checked;
            updateStrategyChart();
        });
    }

    const volumeBreakoutToggle = document.getElementById('volume-breakout-toggle');
    if (volumeBreakoutToggle) {
        volumeBreakoutToggle.addEventListener('change', function() {
            state.strategies.volume_breakout.enabled = this.checked;
            updateStrategyChart();
        });
    }

    // Reset balance button
    const resetBalanceBtn = document.getElementById('reset-balance-btn');
    if (resetBalanceBtn) {
        resetBalanceBtn.addEventListener('click', function() {
            if (confirm('Are you sure you want to reset the paper trading balance to £100?')) {
                resetPaperTradingBalance();
            }
        });
    }

    // Strategy refresh button
    const refreshStrategiesBtn = document.getElementById('refresh-strategies');
    if (refreshStrategiesBtn) {
        refreshStrategiesBtn.addEventListener('click', function() {
            updateStrategyView();
            updateStrategyChart();
        });
    }
}

function switchTab(tabName) {
    // Remove active class from all tab buttons
    document.querySelectorAll('.tab-button').forEach(button => {
        button.classList.remove('active');
    });
    
    // Add active class to clicked tab button
    const activeTabButton = document.querySelector(`[data-tab="${tabName}"]`);
    if (activeTabButton) {
        activeTabButton.classList.add('active');
    }

    // Hide all tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
        content.style.display = 'none';
    });
    
    // Show active tab content
    const activeTabContent = document.getElementById(tabName);
    if (activeTabContent) {
        activeTabContent.classList.add('active');
        activeTabContent.style.display = 'block';
    }

    // Resize charts when switching to their tabs
    if (tabName === 'dashboard' && portfolioChart) {
        setTimeout(() => portfolioChart.resize(), 100);
    }
    if (tabName === 'strategy' && strategyChart) {
        setTimeout(() => strategyChart.resize(), 100);
    }
}

function updateCurrentTime() {
    const now = new Date();
    const timeString = now.toLocaleString('en-GB', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false
    });
    const currentTimeElement = document.getElementById('current-time');
    if (currentTimeElement) {
        currentTimeElement.textContent = timeString;
    }
}

function updateDashboard() {
    // Update header metrics
    const portfolioValueElement = document.getElementById('portfolio-value');
    if (portfolioValueElement) {
        portfolioValueElement.textContent = `£${state.portfolio.current_value.toFixed(2)}`;
    }
    
    const totalReturnElement = document.getElementById('total-return');
    if (totalReturnElement) {
        totalReturnElement.textContent = `+${state.portfolio.total_return.toFixed(1)}%`;
    }
    
    // Update dashboard metrics
    const dashboardPortfolioValue = document.getElementById('dashboard-portfolio-value');
    if (dashboardPortfolioValue) {
        dashboardPortfolioValue.textContent = `£${state.portfolio.current_value.toFixed(2)}`;
    }
    
    const portfolioChange = state.portfolio.current_value - state.portfolio.starting_balance;
    const dashboardPortfolioChange = document.getElementById('dashboard-portfolio-change');
    if (dashboardPortfolioChange) {
        dashboardPortfolioChange.textContent = `+£${portfolioChange.toFixed(2)} (+${state.portfolio.total_return.toFixed(1)}%)`;
    }
    
    const winRateElement = document.getElementById('win-rate');
    if (winRateElement) {
        winRateElement.textContent = `${state.performance_metrics.win_rate.toFixed(1)}%`;
    }
    
    const dailyPnlElement = document.getElementById('daily-pnl');
    if (dailyPnlElement) {
        dailyPnlElement.textContent = `+£${state.portfolio.daily_pnl.toFixed(2)}`;
    }
    
    const profitFactorElement = document.getElementById('profit-factor');
    if (profitFactorElement) {
        profitFactorElement.textContent = state.performance_metrics.profit_factor.toFixed(1);
    }

    // Update trading activity
    updateTradingActivity();
    
    // Update market data
    updateMarketData();
}

function updateTradingActivity() {
    const activityList = document.getElementById('activity-list');
    if (!activityList) return;
    
    activityList.innerHTML = '';

    state.recent_trades.forEach(trade => {
        const activityItem = document.createElement('div');
        activityItem.className = 'activity-item';

        const time = new Date(trade.timestamp).toLocaleTimeString('en-GB', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });

        activityItem.innerHTML = `
            <div class="activity-info">
                <div class="activity-symbol">${trade.symbol}</div>
                <div class="activity-details">${time} • ${trade.strategy}</div>
            </div>
            <div class="activity-side ${trade.side.toLowerCase()}">${trade.side}</div>
            <div class="activity-pnl ${trade.pnl >= 0 ? 'positive' : 'negative'}">
                ${trade.pnl >= 0 ? '+' : ''}£${trade.pnl.toFixed(2)}
            </div>
        `;

        activityList.appendChild(activityItem);
    });
}

function updateMarketData() {
    const marketGrid = document.getElementById('market-grid');
    if (!marketGrid) return;
    
    marketGrid.innerHTML = '';

    Object.entries(state.market_data).forEach(([symbol, data]) => {
        const marketItem = document.createElement('div');
        marketItem.className = 'market-item';

        marketItem.innerHTML = `
            <div class="market-symbol">${symbol}</div>
            <div class="market-price">£${data.price.toLocaleString()}</div>
            <div class="market-change ${data.change_24h >= 0 ? 'positive' : 'negative'}">
                ${data.change_24h >= 0 ? '+' : ''}${data.change_24h.toFixed(1)}%
            </div>
        `;

        marketGrid.appendChild(marketItem);
    });
}

function updateStrategyView() {
    // Strategy stats are already in the HTML, but we could update them here if needed
    updateStrategyChart();
}

function updateRiskView() {
    updateRiskGauges();
    updateCurrentPositions();
}

function updateRiskGauges() {
    // Update portfolio risk gauge
    updateGauge('portfolio-risk-gauge', state.risk_metrics.portfolio_risk.current, state.risk_metrics.portfolio_risk.max);
    
    // Update daily loss gauge
    updateGauge('daily-loss-gauge', state.risk_metrics.daily_loss.current, state.risk_metrics.daily_loss.max);
    
    // Update position count gauge
    updateGauge('position-count-gauge', state.risk_metrics.position_count.current, state.risk_metrics.position_count.max);
}

function updateGauge(gaugeId, current, max) {
    const gauge = document.getElementById(gaugeId);
    if (!gauge) return;
    
    const gaugeFill = gauge.querySelector('.gauge-fill');
    const gaugeText = gauge.querySelector('.gauge-text');
    
    if (!gaugeFill || !gaugeText) return;
    
    const percentage = (current / max) * 100;
    const degrees = (percentage / 100) * 360;
    
    let color = 'var(--color-success)';
    if (percentage > 80) {
        color = 'var(--color-error)';
    } else if (percentage > 60) {
        color = 'var(--color-warning)';
    }
    
    gaugeFill.style.background = `conic-gradient(${color} 0deg, ${color} ${degrees}deg, var(--color-secondary) ${degrees}deg)`;
    gaugeText.textContent = `${current}/${max}`;
}

function updateCurrentPositions() {
    const positionsTable = document.getElementById('positions-table');
    if (!positionsTable) return;
    
    positionsTable.innerHTML = '';

    Object.entries(state.current_positions).forEach(([symbol, position]) => {
        const positionItem = document.createElement('div');
        positionItem.className = 'position-item';

        positionItem.innerHTML = `
            <div class="position-symbol">${symbol}</div>
            <div class="position-details">
                <div class="position-detail">
                    <span class="position-detail-label">Quantity:</span>
                    <span class="position-detail-value">${position.quantity.toFixed(6)}</span>
                </div>
                <div class="position-detail">
                    <span class="position-detail-label">Avg Price:</span>
                    <span class="position-detail-value">£${position.avg_price.toFixed(2)}</span>
                </div>
                <div class="position-detail">
                    <span class="position-detail-label">Current Value:</span>
                    <span class="position-detail-value">£${position.current_value.toFixed(2)}</span>
                </div>
                <div class="position-detail">
                    <span class="position-detail-label">P&L:</span>
                    <span class="position-detail-value ${position.pnl >= 0 ? 'positive' : 'negative'}">
                        ${position.pnl >= 0 ? '+' : ''}£${position.pnl.toFixed(2)}
                    </span>
                </div>
            </div>
        `;

        positionsTable.appendChild(positionItem);
    });
}

function updateSettingsView() {
    // Settings are mostly static forms, but we could update status indicators here
}

function initializePortfolioChart() {
    const ctx = document.getElementById('portfolio-chart');
    if (!ctx) return;
    
    const context = ctx.getContext('2d');
    
    portfolioChart = new Chart(context, {
        type: 'line',
        data: {
            labels: state.portfolio_history.map(item => {
                const date = new Date(item.date);
                return date.toLocaleDateString('en-GB', { month: 'short', day: 'numeric' });
            }),
            datasets: [{
                label: 'Portfolio Value (£)',
                data: state.portfolio_history.map(item => item.value),
                borderColor: '#1FB8CD',
                backgroundColor: 'rgba(31, 184, 205, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#1FB8CD',
                pointBorderColor: '#1FB8CD',
                pointBorderWidth: 2,
                pointRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: '#1FB8CD',
                    borderWidth: 1
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)'
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)',
                        callback: function(value) {
                            return '£' + value.toFixed(0);
                        }
                    }
                }
            },
            elements: {
                point: {
                    hoverRadius: 8
                }
            }
        }
    });
}

function initializeStrategyChart() {
    const ctx = document.getElementById('strategy-chart');
    if (!ctx) return;
    
    const context = ctx.getContext('2d');
    
    strategyChart = new Chart(context, {
        type: 'bar',
        data: {
            labels: ['Momentum', 'Mean Reversion', 'Volume Breakout'],
            datasets: [{
                label: 'Return (%)',
                data: [
                    state.strategies.momentum.return,
                    state.strategies.mean_reversion.return,
                    state.strategies.volume_breakout.return
                ],
                backgroundColor: ['#1FB8CD', '#FFC185', '#B4413C'],
                borderColor: ['#1FB8CD', '#FFC185', '#B4413C'],
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: '#1FB8CD',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return `Return: ${context.parsed.y.toFixed(1)}%`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)'
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)',
                        callback: function(value) {
                            return value.toFixed(1) + '%';
                        }
                    }
                }
            }
        }
    });
}

function updateStrategyChart() {
    if (strategyChart) {
        strategyChart.data.datasets[0].data = [
            state.strategies.momentum.enabled ? state.strategies.momentum.return : 0,
            state.strategies.mean_reversion.enabled ? state.strategies.mean_reversion.return : 0,
            state.strategies.volume_breakout.enabled ? state.strategies.volume_breakout.return : 0
        ];
        strategyChart.update();
    }
}

function resetPaperTradingBalance() {
    state.portfolio.current_value = 100.00;
    state.portfolio.starting_balance = 100.00;
    state.portfolio.total_return = 0;
    state.portfolio.daily_pnl = 0;
    state.portfolio.cash_balance = 100.00;
    state.portfolio.positions_value = 0;
    state.current_positions = {};
    state.recent_trades = [];
    
    // Reset portfolio history
    state.portfolio_history = [{date: new Date().toISOString().split('T')[0], value: 100.0}];
    
    // Update all views
    updateDashboard();
    updateRiskView();
    
    // Update charts
    if (portfolioChart) {
        portfolioChart.data.labels = ['Today'];
        portfolioChart.data.datasets[0].data = [100];
        portfolioChart.update();
    }
    
    alert('Paper trading balance has been reset to £100.00');
}

function startRealTimeUpdates() {
    // Update current time every second
    setInterval(updateCurrentTime, 1000);
    
    // Simulate real-time data updates every 30 seconds
    setInterval(simulateDataUpdates, 30000);
}

function simulateDataUpdates() {
    // Simulate small random changes to market data
    Object.keys(state.market_data).forEach(symbol => {
        const currentPrice = state.market_data[symbol].price;
        const change = (Math.random() - 0.5) * 0.02; // ±1% max change
        const newPrice = currentPrice * (1 + change);
        
        state.market_data[symbol].price = Math.max(0, newPrice);
        state.market_data[symbol].change_24h += change * 100;
    });
    
    // Simulate small portfolio changes
    const portfolioChange = (Math.random() - 0.5) * 0.5; // ±0.25 max change
    state.portfolio.current_value += portfolioChange;
    state.portfolio.daily_pnl += portfolioChange;
    state.portfolio.total_return = ((state.portfolio.current_value - state.portfolio.starting_balance) / state.portfolio.starting_balance) * 100;
    
    // Update positions based on market changes
    Object.keys(state.current_positions).forEach(symbol => {
        if (state.market_data[symbol]) {
            const currentPrice = state.market_data[symbol].price;
            const position = state.current_positions[symbol];
            position.current_value = position.quantity * currentPrice;
            position.pnl = position.current_value - (position.quantity * position.avg_price);
        }
    });
    
    // Occasionally add new trades
    if (Math.random() < 0.3) { // 30% chance
        addRandomTrade();
    }
    
    // Update all views
    updateDashboard();
    updateRiskView();
    
    // Update charts
    if (portfolioChart) {
        portfolioChart.data.datasets[0].data[portfolioChart.data.datasets[0].data.length - 1] = state.portfolio.current_value;
        portfolioChart.update('none');
    }
}

function addRandomTrade() {
    const symbols = Object.keys(state.market_data);
    const strategies = ['momentum', 'mean_reversion', 'volume_breakout'];
    const sides = ['BUY', 'SELL'];
    
    const symbol = symbols[Math.floor(Math.random() * symbols.length)];
    const strategy = strategies[Math.floor(Math.random() * strategies.length)];
    const side = sides[Math.floor(Math.random() * sides.length)];
    const price = state.market_data[symbol].price;
    const quantity = Math.random() * 0.1; // Random quantity
    const pnl = (Math.random() - 0.4) * 5; // Slightly biased towards positive
    
    const trade = {
        id: Date.now(),
        timestamp: new Date().toISOString(),
        symbol: symbol,
        side: side,
        quantity: quantity,
        price: price,
        pnl: pnl,
        strategy: strategy
    };
    
    // Add to beginning of trades array
    state.recent_trades.unshift(trade);
    
    // Keep only last 10 trades
    if (state.recent_trades.length > 10) {
        state.recent_trades = state.recent_trades.slice(0, 10);
    }
    
    // Update performance metrics
    state.performance_metrics.total_trades++;
    if (pnl > 0) {
        state.performance_metrics.winning_trades++;
    }
    state.performance_metrics.win_rate = (state.performance_metrics.winning_trades / state.performance_metrics.total_trades) * 100;
}