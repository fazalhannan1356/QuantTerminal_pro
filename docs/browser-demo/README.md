# Browser demonstration

A dependency-free, browser-native companion to the Python Streamlit application. Includes a deterministic synthetic price replay, configurable EMA crossover, next-bar fills, fees/slippage, trade log and paper-account controls. No live market data or real orders.

## Run locally

```bash
python -m http.server 8000 --directory docs/browser-demo
```

Open http://localhost:8000 in a browser. For research and portfolio demonstration only. No financial advice. All processing runs locally; no secrets or credentials are required.
