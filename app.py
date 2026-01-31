"""
Quant Trading Terminal - Streamlit UI
A professional trading terminal for backtesting and paper trading cryptocurrency strategies
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path
import time
from datetime import datetime

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from engine.backtester import Backtester
from engine.paper_engine import PaperEngine
from utils.api_wrapper import start_price_feed, stop_price_feed, get_current_price, is_feed_running

# Page configuration
st.set_page_config(
    page_title="Quant Trading Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 1rem 2rem;
        font-size: 1.1rem;
    }
    .live-price {
        font-size: 4rem;
        font-weight: bold;
        color: #2962ff;
        text-align: center;
    }
    .trade-button {
        font-size: 1.2rem;
        font-weight: bold;
        padding: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Paper Engine
paper_engine = PaperEngine()

# Header
st.markdown('<h1 class="main-header">📈 Quant Trading Terminal</h1>', unsafe_allow_html=True)
st.markdown("---")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔴 Live Dashboard", "📊 Overview", "🔬 Backtesting", "📚 Documentation"])

# Tab 1: Live Dashboard (Paper Trading)
with tab1:
    st.header("🔴 Live Paper Trading Dashboard")
    
    # Start price feed if not running
    if not is_feed_running():
        start_price_feed(symbols=['BTC/USDT'], update_interval=2.0)
    
    # Create placeholders for live updates
    price_placeholder = st.empty()
    account_placeholder = st.empty()
    positions_placeholder = st.empty()
    
    # Sidebar for Quick Trade
    with st.sidebar:
        st.markdown("---")
        st.subheader("⚡ Quick Trade")
        
        trade_amount = st.number_input(
            "Trade Amount (USDT)",
            min_value=10.0,
            max_value=10000.0,
            value=100.0,
            step=10.0
        )
        
        slippage = st.number_input(
            "Slippage %",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.01,
            format="%.2f"
        ) / 100
        
        col1, col2 = st.columns(2)
        
        with col1:
            buy_button = st.button("🟢 BUY", type="primary", use_container_width=True)
        
        with col2:
            sell_button = st.button("🔴 SELL", type="secondary", use_container_width=True)
        
        st.markdown("---")
        
        # Kill Switch
        st.subheader("🔴 Kill Switch")
        st.warning("⚠️ This will close all positions and reset your balance!")
        
        if st.button("🛑 RESET ACCOUNT", type="secondary", use_container_width=True):
            paper_engine.reset_account(10000.0)
            st.success("✅ Account reset to $10,000")
            st.rerun()
    
    # Get current price
    current_price = get_current_price('BTC/USDT')
    
    if current_price is None:
        st.warning("⏳ Fetching live price data... Please wait a moment.")
        time.sleep(2)
        st.rerun()
    else:
        # Handle Buy/Sell actions
        if buy_button:
            result = paper_engine.execute_trade(
                symbol='BTC/USDT',
                side='buy',
                amount=trade_amount,
                current_price=current_price,
                slippage_pct=slippage
            )
            
            if result['success']:
                st.success(f"✅ {result['message']}")
            else:
                st.error(f"❌ {result['error']}")
            
            time.sleep(1)
            st.rerun()
        
        if sell_button:
            result = paper_engine.execute_trade(
                symbol='BTC/USDT',
                side='sell',
                amount=trade_amount,
                current_price=current_price,
                slippage_pct=slippage
            )
            
            if result['success']:
                st.success(f"✅ {result['message']}")
            else:
                st.error(f"❌ {result['error']}")
            
            time.sleep(1)
            st.rerun()
        
        # Display Live Price
        with price_placeholder.container():
            st.subheader("💹 Live BTC Price")
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.metric(
                    label="BTC/USDT",
                    value=f"${current_price:,.2f}",
                    delta=None
                )
            
            with col2:
                if 'live_prices' in st.session_state and 'BTC/USDT' in st.session_state.live_prices:
                    price_data = st.session_state.live_prices['BTC/USDT']
                    st.metric("24h High", f"${price_data.get('high', 0):,.2f}")
            
            with col3:
                if 'live_prices' in st.session_state and 'BTC/USDT' in st.session_state.live_prices:
                    price_data = st.session_state.live_prices['BTC/USDT']
                    st.metric("24h Low", f"${price_data.get('low', 0):,.2f}")
        
        st.markdown("---")
        
        # Virtual Account Summary
        with account_placeholder.container():
            st.subheader("💰 Virtual Account Summary")
            
            current_prices = {'BTC/USDT': current_price}
            summary = paper_engine.get_account_summary(current_prices)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Cash Balance",
                    f"${summary['balance']:,.2f}"
                )
            
            with col2:
                pnl_delta = f"${summary['open_pnl']:+,.2f}" if summary['open_pnl'] != 0 else None
                st.metric(
                    "Open P&L",
                    f"${summary['open_pnl']:+,.2f}",
                    delta=pnl_delta,
                    delta_color="normal" if summary['open_pnl'] >= 0 else "inverse"
                )
            
            with col3:
                st.metric(
                    "Total Equity",
                    f"${summary['total_equity']:,.2f}",
                    delta=f"{summary['total_return']:+.2f}%"
                )
            
            with col4:
                st.metric(
                    "Open Positions",
                    summary['open_positions']
                )
            
            col5, col6, col7, col8 = st.columns(4)
            
            with col5:
                st.metric("Realized P&L", f"${summary['realized_pnl']:+,.2f}")
            
            with col6:
                st.metric("Total P&L", f"${summary['total_pnl']:+,.2f}")
            
            with col7:
                st.metric("Total Return", f"{summary['total_return']:+.2f}%")
            
            with col8:
                st.metric("Total Trades", summary['total_trades'])
        
        st.markdown("---")
        
        # Open Positions
        with positions_placeholder.container():
            st.subheader("📊 Open Positions")
            
            positions_df = paper_engine.get_positions_df(current_prices)
            
            if not positions_df.empty:
                st.dataframe(
                    positions_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No open positions. Use the Quick Trade panel to start trading!")
        
        st.markdown("---")
        
        # Trade History
        st.subheader("📋 Trade History")
        
        trade_history_df = paper_engine.get_trade_history_df()
        
        if not trade_history_df.empty:
            st.dataframe(
                trade_history_df,
                use_container_width=True,
                hide_index=True,
                height=300
            )
            
            # Download button
            csv = trade_history_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Trade History (CSV)",
                data=csv,
                file_name=f"paper_trades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No trades yet. Start trading to build your history!")
        
        # Auto-refresh button
        st.markdown("---")
        if st.button("🔄 Refresh Data"):
            st.rerun()

# Tab 2: Overview
with tab2:
    st.header("Welcome to the Quant Trading Terminal")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        ### 🎯 Strategy
        9/21 EMA Crossover
        
        A momentum-based strategy that identifies trend changes using exponential moving averages.
        """)
    
    with col2:
        st.success("""
        ### 💰 Features
        - Real market data via CCXT
        - Slippage simulation
        - Commission modeling
        - Advanced metrics
        """)
    
    with col3:
        st.warning("""
        ### 📊 Metrics
        - Total Return
        - Max Drawdown
        - Sharpe Ratio
        - Win Rate
        """)
    
    st.markdown("---")
    
    st.subheader("About the Strategy")
    st.write("""
    The **9/21 EMA Crossover Strategy** is a trend-following approach that generates signals based on 
    the interaction between two exponential moving averages:
    
    - **Fast EMA (9 periods)**: Reacts quickly to recent price changes
    - **Slow EMA (21 periods)**: Provides a longer-term trend perspective
    
    **Buy Signal**: When the fast EMA crosses above the slow EMA (bullish crossover)
    
    **Sell Signal**: When the fast EMA crosses below the slow EMA (bearish crossover)
    
    This strategy accounts for real-world trading costs including:
    - **Slippage**: Price difference between order placement and execution
    - **Commissions**: Exchange trading fees
    """)

# Tab 3: Backtesting
with tab3:
    st.header("🔬 Strategy Backtesting")
    
    # Sidebar for inputs
    with st.sidebar:
        st.subheader("⚙️ Backtest Configuration")
        
        # Asset selection
        asset = st.selectbox(
            "Select Asset",
            ["BTC/USDT", "ETH/USDT", "BNB/USDT", "SOL/USDT", "XRP/USDT"],
            index=0
        )
        
        # Timeframe selection
        timeframe = st.selectbox(
            "Timeframe",
            ["1d", "4h", "1h", "15m"],
            index=0
        )
        
        # Period selection
        years = st.slider(
            "Historical Period (years)",
            min_value=1,
            max_value=5,
            value=2,
            step=1
        )
        
        st.markdown("---")
        
        # Strategy parameters
        st.subheader("📊 Strategy Parameters")
        
        fast_ema = st.number_input(
            "Fast EMA Period",
            min_value=3,
            max_value=50,
            value=9,
            step=1
        )
        
        slow_ema = st.number_input(
            "Slow EMA Period",
            min_value=10,
            max_value=200,
            value=21,
            step=1
        )
        
        st.markdown("---")
        
        # Cost parameters
        st.subheader("💸 Cost Parameters")
        
        slippage_pct = st.number_input(
            "Slippage %",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.01,
            format="%.2f"
        ) / 100
        
        commission_pct = st.number_input(
            "Commission %",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.01,
            format="%.2f"
        ) / 100
        
        initial_capital = st.number_input(
            "Initial Capital ($)",
            min_value=1000,
            max_value=1000000,
            value=10000,
            step=1000
        )
        
        st.markdown("---")
        
        # Run backtest button
        run_button = st.button("🚀 Run Backtest", type="primary", use_container_width=True)
    
    # Main content area
    if run_button:
        with st.spinner(f"Fetching {asset} data and running backtest..."):
            try:
                # Initialize backtester
                backtester = Backtester(
                    exchange_id='binance',
                    slippage_pct=slippage_pct,
                    commission_pct=commission_pct
                )
                
                # Run backtest
                results = backtester.run(
                    symbol=asset,
                    timeframe=timeframe,
                    years=years,
                    fast_ema=int(fast_ema),
                    slow_ema=int(slow_ema),
                    initial_capital=initial_capital
                )
                
                # Store results in session state
                st.session_state['results'] = results
                st.session_state['backtester'] = backtester
                
                st.success("✅ Backtest completed successfully!")
                
            except Exception as e:
                st.error(f"❌ Error running backtest: {str(e)}")
                st.stop()
    
    # Display results if available
    if 'results' in st.session_state and 'backtester' in st.session_state:
        results = st.session_state['results']
        backtester = st.session_state['backtester']
        
        # Performance Metrics
        st.subheader("📊 Performance Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Return",
                f"{results['total_return']:,.2f}%",
                delta=f"${results['final_equity'] - results['initial_capital']:,.2f}"
            )
        
        with col2:
            st.metric(
                "Max Drawdown",
                f"{results['max_drawdown']:.2f}%",
                delta=None,
                delta_color="inverse"
            )
        
        with col3:
            st.metric(
                "Sharpe Ratio",
                f"{results['sharpe_ratio']:.3f}",
                delta=None
            )
        
        with col4:
            st.metric(
                "Win Rate",
                f"{results['win_rate']:.2f}%",
                delta=None
            )
        
        col5, col6, col7, col8 = st.columns(4)
        
        with col5:
            st.metric("Initial Capital", f"${results['initial_capital']:,.2f}")
        
        with col6:
            st.metric("Final Equity", f"${results['final_equity']:,.2f}")
        
        with col7:
            st.metric("Total Trades", results['total_trades'])
        
        with col8:
            avg_trade = (results['final_equity'] - results['initial_capital']) / results['total_trades'] if results['total_trades'] > 0 else 0
            st.metric("Avg Trade P&L", f"${avg_trade:,.2f}")
        
        st.markdown("---")
        
        # Chart 1: Price with EMA lines
        st.subheader("📈 Price Chart with EMA Indicators")
        
        fig_price = go.Figure()
        
        # Add candlestick
        fig_price.add_trace(go.Candlestick(
            x=backtester.data.index,
            open=backtester.data['open'],
            high=backtester.data['high'],
            low=backtester.data['low'],
            close=backtester.data['close'],
            name='Price',
            increasing_line_color='#26a69a',
            decreasing_line_color='#ef5350'
        ))
        
        # Add EMA lines
        fig_price.add_trace(go.Scatter(
            x=backtester.data.index,
            y=backtester.data['ema_fast'],
            mode='lines',
            name=f'EMA {int(fast_ema)}',
            line=dict(color='#2962ff', width=2)
        ))
        
        fig_price.add_trace(go.Scatter(
            x=backtester.data.index,
            y=backtester.data['ema_slow'],
            mode='lines',
            name=f'EMA {int(slow_ema)}',
            line=dict(color='#ff6d00', width=2)
        ))
        
        # Add buy/sell markers
        trades_df = results['trades']
        if not trades_df.empty:
            buy_trades = trades_df[trades_df['type'] == 'BUY']
            sell_trades = trades_df[trades_df['type'].str.contains('SELL')]
            
            if not buy_trades.empty:
                fig_price.add_trace(go.Scatter(
                    x=buy_trades['timestamp'],
                    y=buy_trades['price'],
                    mode='markers',
                    name='Buy',
                    marker=dict(
                        symbol='triangle-up',
                        size=15,
                        color='#00e676',
                        line=dict(color='white', width=2)
                    )
                ))
            
            if not sell_trades.empty:
                fig_price.add_trace(go.Scatter(
                    x=sell_trades['timestamp'],
                    y=sell_trades['price'],
                    mode='markers',
                    name='Sell',
                    marker=dict(
                        symbol='triangle-down',
                        size=15,
                        color='#ff1744',
                        line=dict(color='white', width=2)
                    )
                ))
        
        fig_price.update_layout(
            title=f"{asset} Price Chart with Trade Signals",
            xaxis_title="Date",
            yaxis_title="Price (USDT)",
            hovermode='x unified',
            height=600,
            template='plotly_white',
            xaxis_rangeslider_visible=False
        )
        
        st.plotly_chart(fig_price, use_container_width=True)
        
        st.markdown("---")
        
        # Chart 2: Equity Curve
        st.subheader("💰 Equity Curve (Cumulative Profits)")
        
        fig_equity = make_subplots(
            rows=2, cols=1,
            row_heights=[0.7, 0.3],
            subplot_titles=('Portfolio Equity', 'Drawdown'),
            vertical_spacing=0.1
        )
        
        # Equity curve
        fig_equity.add_trace(
            go.Scatter(
                x=results['equity_curve'].index,
                y=results['equity_curve']['equity'],
                mode='lines',
                name='Equity',
                line=dict(color='#2962ff', width=2),
                fill='tozeroy',
                fillcolor='rgba(41, 98, 255, 0.1)'
            ),
            row=1, col=1
        )
        
        # Add initial capital line
        fig_equity.add_trace(
            go.Scatter(
                x=results['equity_curve'].index,
                y=[results['initial_capital']] * len(results['equity_curve']),
                mode='lines',
                name='Initial Capital',
                line=dict(color='gray', width=1, dash='dash')
            ),
            row=1, col=1
        )
        
        # Drawdown
        fig_equity.add_trace(
            go.Scatter(
                x=results['equity_curve'].index,
                y=results['equity_curve']['drawdown'] * 100,
                mode='lines',
                name='Drawdown',
                line=dict(color='#ff1744', width=2),
                fill='tozeroy',
                fillcolor='rgba(255, 23, 68, 0.1)'
            ),
            row=2, col=1
        )
        
        fig_equity.update_xaxes(title_text="Date", row=2, col=1)
        fig_equity.update_yaxes(title_text="Equity ($)", row=1, col=1)
        fig_equity.update_yaxes(title_text="Drawdown (%)", row=2, col=1)
        
        fig_equity.update_layout(
            height=700,
            hovermode='x unified',
            template='plotly_white',
            showlegend=True
        )
        
        st.plotly_chart(fig_equity, use_container_width=True)
        
        st.markdown("---")
        
        # Trade Log
        st.subheader("📋 Trade Log")
        
        if not trades_df.empty:
            # Format the trades dataframe for display
            display_df = trades_df.copy()
            display_df['timestamp'] = pd.to_datetime(display_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
            display_df['price'] = display_df['price'].apply(lambda x: f"${x:,.2f}")
            display_df['amount'] = display_df['amount'].apply(lambda x: f"{x:.6f}")
            
            if 'commission' in display_df.columns:
                display_df['commission'] = display_df['commission'].apply(lambda x: f"${x:.2f}")
            
            if 'pnl' in display_df.columns:
                display_df['pnl'] = display_df['pnl'].apply(lambda x: f"${x:.2f}" if pd.notna(x) else "-")
            
            st.dataframe(
                display_df,
                use_container_width=True,
                height=400
            )
            
            # Download button for trades
            csv = trades_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Trade Log (CSV)",
                data=csv,
                file_name=f"trades_{asset.replace('/', '_')}_{timeframe}.csv",
                mime="text/csv"
            )
        else:
            st.info("No trades were executed during this backtest period.")
    
    else:
        st.info("👈 Configure your backtest parameters in the sidebar and click 'Run Backtest' to begin.")

# Tab 4: Documentation
with tab4:
    st.header("📚 Documentation")
    
    st.subheader("How to Use the Quant Trading Terminal")
    
    st.markdown("""
    ### Getting Started
    
    1. **Navigate to the Backtesting Tab**: Click on the "🔬 Backtesting" tab above.
    
    2. **Configure Your Backtest**: Use the sidebar to set:
       - Asset to trade (e.g., BTC/USDT)
       - Timeframe (1d for daily data)
       - Historical period (1-5 years)
       - Strategy parameters (EMA periods)
       - Cost parameters (slippage and commission)
       - Initial capital
    
    3. **Run the Backtest**: Click the "🚀 Run Backtest" button.
    
    4. **Analyze Results**: Review the performance metrics, charts, and trade log.
    
    ### Understanding the Metrics
    
    - **Total Return**: Percentage gain/loss from initial to final capital
    - **Max Drawdown**: Largest peak-to-trough decline in equity (measures risk)
    - **Sharpe Ratio**: Risk-adjusted return (higher is better, >1 is good, >2 is excellent)
    - **Win Rate**: Percentage of profitable trades
    
    ### Strategy Explanation
    
    The 9/21 EMA Crossover is a momentum strategy that:
    - Buys when the 9-period EMA crosses above the 21-period EMA
    - Sells when the 9-period EMA crosses below the 21-period EMA
    
    ### Cost Modeling
    
    This terminal models real-world trading costs:
    - **Slippage**: Simulates the price difference between decision and execution
    - **Commission**: Models exchange trading fees (typically 0.1% per trade)
    
    ### Tips for Better Results
    
    1. **Longer timeframes** (1d, 4h) tend to produce more reliable signals
    2. **Test different EMA periods** to find optimal parameters
    3. **Consider drawdown** as much as returns - lower is better
    4. **Use longer historical periods** for more robust backtests
    
    ### Disclaimer
    
    This tool is for educational and research purposes only. Past performance does not guarantee 
    future results. Always conduct thorough due diligence before trading with real capital.
    """)
    
    st.markdown("---")
    
    st.subheader("Technical Stack")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Backend:**
        - Python 3.x
        - CCXT (Exchange connectivity)
        - pandas (Data processing)
        - pandas_ta (Technical indicators)
        - NumPy (Numerical computations)
        """)
    
    with col2:
        st.markdown("""
        **Frontend:**
        - Streamlit (Web framework)
        - Plotly (Interactive charts)
        - Custom CSS styling
        """)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    <p>Quant Trading Terminal v1.0 | Built with Streamlit & CCXT</p>
    <p>⚠️ For educational purposes only. Not financial advice.</p>
    </div>
    """,
    unsafe_allow_html=True
)
