import plotly.graph_objects as go

# Portfolio performance data
days = [0, 5, 10, 15, 20, 25, 30]
balance = [100.0, 103.2, 108.5, 115.3, 119.8, 122.1, 127.5]
cumulative_return = [0, 3.2, 8.5, 15.3, 19.8, 22.1, 27.5]

# Create the main figure
fig = go.Figure()

# Add portfolio balance line (primary)
fig.add_trace(go.Scatter(
    x=days,
    y=balance,
    mode='lines+markers',
    name='Portfolio (£)',
    line=dict(color='#1FB8CD', width=4),
    marker=dict(size=12, color='#1FB8CD', symbol='circle'),
    hovertemplate='Day %{x}<br>Portfolio: £%{y:.2f}<br>Total Return: +%{customdata:.1f}%<extra></extra>',
    customdata=cumulative_return
))

# Add cumulative return percentage line (secondary y-axis)
fig.add_trace(go.Scatter(
    x=days,
    y=cumulative_return,
    mode='lines+markers',
    name='Cumulative Return (%)',
    line=dict(color='#2E8B57', width=3, dash='dot'),
    marker=dict(size=8, color='#2E8B57', symbol='diamond'),
    yaxis='y2',
    hovertemplate='Day %{x}<br>Cumulative Return: +%{y:.1f}%<extra></extra>'
))

# Update layout with dual y-axes
fig.update_layout(
    title='Trading Bot Performance Dashboard',
    xaxis_title='Trading Days',
    yaxis=dict(
        title='Portfolio Value (£)',
        side='left',
        range=[95, 135],
        tickformat='£.0f'
    ),
    yaxis2=dict(
        title='Cumulative Return (%)',
        side='right',
        overlaying='y',
        range=[0, 30],
        tickformat='+.1f%',
        showgrid=False
    ),
    hovermode='x unified',
    legend=dict(orientation='h', yanchor='bottom', y=1.05, xanchor='center', x=0.5)
)

# Add comprehensive performance summary
fig.add_annotation(
    x=0.02, y=0.98,
    xref='paper', yref='paper',
    text='<b>Performance Summary</b><br>' +
         '📈 Total Return: +27.5%<br>' +
         '🎯 Win Rate: 68%<br>' +
         '⚡ Profit Factor: 2.3<br>' +
         '📉 Max Drawdown: -5.2%<br>' +
         '📊 Sharpe Ratio: 1.8<br>' +
         '🔄 Total Trades: 95',
    showarrow=False,
    align='left',
    bgcolor='rgba(240,248,255,0.95)',
    bordercolor='#1FB8CD',
    borderwidth=2,
    font=dict(size=11, color='#13343B')
)

# Add strategy breakdown
fig.add_annotation(
    x=0.98, y=0.98,
    xref='paper', yref='paper',
    text='<b>Strategy Performance</b><br>' +
         '🚀 Momentum: +15.2% (68% win)<br>' +
         '🔄 Mean Reversion: +8.7% (72% win)<br>' +
         '📊 Volume Breakout: +3.6% (58% win)<br><br>' +
         '<b>Current Risk Status</b><br>' +
         '⚠️ Portfolio Risk: 12% / 15%<br>' +
         '📉 Daily Loss: 0.8% / 2.0%<br>' +
         '📋 Active Positions: 2 / 3',
    showarrow=False,
    align='right',
    bgcolor='rgba(240,255,240,0.95)',
    bordercolor='#2E8B57',
    borderwidth=2,
    font=dict(size=11, color='#13343B')
)

# Add key milestones
fig.add_annotation(
    x=0, y=100,
    text='Start<br>£100',
    showarrow=True,
    arrowhead=2,
    arrowsize=1.5,
    arrowwidth=3,
    arrowcolor='#5D878F',
    ax=25, ay=-35,
    bgcolor='white',
    bordercolor='#5D878F',
    borderwidth=2,
    font=dict(size=10, color='#13343B')
)

fig.add_annotation(
    x=30, y=127.5,
    text='Current<br>£127.50<br>+27.5%',
    showarrow=True,
    arrowhead=2,
    arrowsize=1.5,
    arrowwidth=3,
    arrowcolor='#2E8B57',
    ax=-30, ay=-40,
    bgcolor='rgba(46,139,87,0.1)',
    bordercolor='#2E8B57',
    borderwidth=2,
    font=dict(size=10, color='#13343B')
)

# Style the grid and axes
fig.update_xaxes(
    showgrid=True, 
    gridwidth=1, 
    gridcolor='rgba(128,128,128,0.2)',
    tickmode='linear',
    dtick=5
)
fig.update_yaxes(
    showgrid=True, 
    gridwidth=1, 
    gridcolor='rgba(128,128,128,0.2)'
)

# Ensure traces don't clip
fig.update_traces(cliponaxis=False)

# Save as both PNG and SVG
fig.write_image("trading_dashboard.png")
fig.write_image("trading_dashboard.svg", format="svg")

fig.show()