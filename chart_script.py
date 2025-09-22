# Create a comprehensive system architecture diagram for the crypto trading bot
diagram_code = """
flowchart TD
    %% Main Components (rectangles)
    MB[Main Trading Bot<br/>crypto_bot.py<br/>🤖 24/7 Operation]
    
    %% Strategy Components (rounded rectangles) 
    TS(Trading Strategies<br/>• Momentum<br/>• Mean Reversion<br/>• Volume Breakout)
    TI(Technical Indicators<br/>• RSI, MACD<br/>• Bollinger Bands<br/>• EMAs, SMAs)
    RM(Risk Management<br/>• Position Sizing<br/>• Stop Loss/Take Profit<br/>• Daily Limits)
    
    %% Data & Interface Components (rectangles)
    DC[Data Collector<br/>📡 Real-time Feeds<br/>WebSocket Streams]
    WI[Web Dashboard<br/>📊 Live Monitoring<br/>Control Interface]
    DB[SQLite Database<br/>💾 Trade History<br/>Market Data & Performance]
    
    %% Data Sources (circles)
    CG((CoinGecko<br/>API<br/>📈))
    BA((Binance<br/>API/WebSocket<br/>⚡))
    CB((Coinbase<br/>API<br/>🔄))
    
    %% Outputs (diamonds)
    TE{Trade Execution<br/>💰 Paper Trading<br/>£100 Start}
    PM{Portfolio<br/>Management<br/>📈}
    PR{Performance<br/>Reports<br/>📋}
    
    %% Main connections from trading bot
    MB --> TS
    MB --> TI  
    MB --> RM
    MB --> DC
    MB --> WI
    MB --> DB
    
    %% Data source connections
    DC --> CG
    DC --> BA
    DC --> CB
    
    %% Output connections
    TS --> TE
    RM --> PM
    WI --> PR
    
    %% Additional data flows
    TI --> TS
    DB --> WI
    TE --> DB
    PM --> DB
    
    %% Style definitions for different component types
    classDef mainBot fill:#1FB8CD,stroke:#13343B,stroke-width:3px,color:#fff
    classDef strategy fill:#2E8B57,stroke:#13343B,stroke-width:2px,color:#fff
    classDef dataSource fill:#D2BA4C,stroke:#964325,stroke-width:2px,color:#fff
    classDef output fill:#DB4545,stroke:#B4413C,stroke-width:2px,color:#fff
    classDef storage fill:#5D878F,stroke:#13343B,stroke-width:2px,color:#fff
    classDef interface fill:#944454,stroke:#13343B,stroke-width:2px,color:#fff
    
    %% Apply styles
    class MB mainBot
    class TS,TI,RM strategy
    class CG,BA,CB dataSource
    class TE,PM,PR output
    class DB storage
    class WI,DC interface
"""

# Create the diagram with both PNG and SVG outputs
png_filepath, svg_filepath = create_mermaid_diagram(diagram_code, 'crypto_trading_bot_architecture.png', 'crypto_trading_bot_architecture.svg', width=1400, height=1000)

print(f"System architecture diagram saved as:")
print(f"PNG: {png_filepath}")
print(f"SVG: {svg_filepath}")