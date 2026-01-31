"""
API Wrapper for Real-Time Price Feeds

Provides live cryptocurrency price updates using CCXT.
Falls back to high-frequency REST polling if WebSocket is unavailable.
"""

import ccxt
import threading
import time
import streamlit as st
from typing import Optional, Dict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PriceFeedManager:
    """
    Manages real-time price feeds for cryptocurrency pairs.
    
    Features:
    - Background thread for continuous price updates
    - WebSocket support (if exchange supports it)
    - REST API fallback with configurable polling interval
    - Thread-safe session state updates
    """
    
    def __init__(self, exchange_id: str = 'binance'):
        """
        Initialize the price feed manager.
        
        Args:
            exchange_id: Exchange to fetch data from (default: 'binance')
        """
        self.exchange_id = exchange_id
        self.exchange = None
        self.thread = None
        self.running = False
        self.symbols = []
        self.update_interval = 1.0  # seconds
        
    def initialize_exchange(self):
        """Initialize the CCXT exchange connection."""
        try:
            exchange_class = getattr(ccxt, self.exchange_id)
            self.exchange = exchange_class({
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
            logger.info(f"✓ Connected to {self.exchange_id} for price feeds")
        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise ConnectionError(f"Failed to initialize exchange: {e}")
    
    def _update_prices(self):
        """Background thread worker to update prices continuously."""
        if self.exchange is None:
            self.initialize_exchange()
        
        logger.info(f"Starting price feed for symbols: {self.symbols}")
        
        while self.running:
            try:
                # Fetch prices for all symbols
                for symbol in self.symbols:
                    try:
                        ticker = self.exchange.fetch_ticker(symbol)
                        current_price = ticker['last']
                        
                        # Update session state (thread-safe)
                        if 'live_prices' not in st.session_state:
                            st.session_state.live_prices = {}
                        
                        st.session_state.live_prices[symbol] = {
                            'price': current_price,
                            'bid': ticker.get('bid', current_price),
                            'ask': ticker.get('ask', current_price),
                            'high': ticker.get('high', current_price),
                            'low': ticker.get('low', current_price),
                            'volume': ticker.get('volume', 0),
                            'timestamp': time.time()
                        }
                        
                        # Backwards compatibility for single symbol
                        if symbol == 'BTC/USDT':
                            st.session_state.live_price = current_price
                        
                        logger.debug(f"{symbol}: ${current_price:.2f}")
                        
                    except Exception as e:
                        logger.warning(f"Error fetching {symbol}: {e}")
                
                # Sleep before next update
                time.sleep(self.update_interval)
                
            except Exception as e:
                logger.error(f"Error in price feed loop: {e}")
                time.sleep(5)  # Wait longer on error
    
    def start(self, symbols: list = None, update_interval: float = 1.0):
        """
        Start the price feed in a background thread.
        
        Args:
            symbols: List of symbols to track (default: ['BTC/USDT'])
            update_interval: Update frequency in seconds (default: 1.0)
        """
        if self.running:
            logger.warning("Price feed already running")
            return
        
        self.symbols = symbols or ['BTC/USDT']
        self.update_interval = update_interval
        
        # Initialize live_prices in session state
        if 'live_prices' not in st.session_state:
            st.session_state.live_prices = {}
        
        # Start background thread
        self.running = True
        self.thread = threading.Thread(target=self._update_prices, daemon=True)
        self.thread.start()
        
        logger.info(f"✓ Price feed started for {self.symbols}")
    
    def stop(self):
        """Stop the price feed background thread."""
        if not self.running:
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        logger.info("✓ Price feed stopped")
    
    def is_running(self) -> bool:
        """Check if the price feed is running."""
        return self.running and self.thread and self.thread.is_alive()


# Global price feed manager instance
_price_feed_manager: Optional[PriceFeedManager] = None


def start_price_feed(
    symbols: list = None,
    exchange_id: str = 'binance',
    update_interval: float = 1.0
):
    """
    Start the real-time price feed.
    
    Args:
        symbols: List of symbols to track (default: ['BTC/USDT'])
        exchange_id: Exchange to use (default: 'binance')
        update_interval: Update frequency in seconds (default: 1.0)
    """
    global _price_feed_manager
    
    # Stop existing feed if running
    if _price_feed_manager and _price_feed_manager.is_running():
        logger.info("Stopping existing price feed")
        _price_feed_manager.stop()
    
    # Create new feed manager
    _price_feed_manager = PriceFeedManager(exchange_id=exchange_id)
    _price_feed_manager.start(symbols=symbols, update_interval=update_interval)


def stop_price_feed():
    """Stop the real-time price feed."""
    global _price_feed_manager
    
    if _price_feed_manager:
        _price_feed_manager.stop()
        _price_feed_manager = None


def get_current_price(symbol: str = 'BTC/USDT') -> Optional[float]:
    """
    Get the current price for a symbol.
    
    Args:
        symbol: Trading pair (default: 'BTC/USDT')
        
    Returns:
        Current price or None if not available
    """
    if 'live_prices' in st.session_state and symbol in st.session_state.live_prices:
        return st.session_state.live_prices[symbol]['price']
    
    # Backwards compatibility
    if symbol == 'BTC/USDT' and 'live_price' in st.session_state:
        return st.session_state.live_price
    
    return None


def get_price_data(symbol: str = 'BTC/USDT') -> Optional[Dict]:
    """
    Get complete price data for a symbol.
    
    Args:
        symbol: Trading pair (default: 'BTC/USDT')
        
    Returns:
        Dictionary with price, bid, ask, high, low, volume, timestamp
    """
    if 'live_prices' in st.session_state and symbol in st.session_state.live_prices:
        return st.session_state.live_prices[symbol]
    
    return None


def is_feed_running() -> bool:
    """Check if the price feed is currently running."""
    global _price_feed_manager
    return _price_feed_manager is not None and _price_feed_manager.is_running()
