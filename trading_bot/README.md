# Binance Futures Testnet Trading Bot

A Python-based command-line interface (CLI) trading bot for the Binance Futures Testnet (USDT-M). This bot allows you to easily place `MARKET`, `LIMIT`, and `STOP_MARKET` orders using a robust, interactive CLI menu or via direct command-line arguments.

## Features
- **Binance Futures Testnet** Integration (100% simulated trading without real capital).
- Supports **MARKET**, **LIMIT**, and **STOP_MARKET** orders.
- Direct standard REST requests with safe HMAC SHA-256 signatures.
- **Interactive Mode**: Guided prompts with validation for missing arguments.
- **CLI Mode**: Direct execution via arguments for automation.
- Proper request and error logging into `logs/trading_bot.log`.
- Input validation (Symbol structure, quantity ranges, order types).
- Retries on transient network errors.

## Prerequisites

- Python 3.8+
- Active internet connection

## Installation

1. Copy this repository to your local machine.
2. Open a terminal and navigate to the `trading_bot` directory.
   ```bash
   cd trading_bot
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Obtaining Binance Testnet API Credentials

To trade on the Binance Futures Testnet, you need API credentials.
1. Visit the [Binance Futures Testnet](https://testnet.binancefuture.com/) portal.
2. Log in using your GitHub account (or Binance testnet account).
3. Scroll down to the bottom of the page in the "API Key" panel or go to the API Management section.
4. Generate a new API Key.
5. You will see an **API Key** and an **API Secret**. Keep these secure.

## Setup

1. Copy the `.env.example` file to `.env` (or rename it).
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and insert your Binance Testnet keys:
   ```env
   BINANCE_API_KEY=your_actual_testnet_api_key_here
   BINANCE_API_SECRET=your_actual_testnet_api_secret_here
   ```

## Usage

You can use the bot in **Interactive Mode** or **CLI Mode**.

### 1. Interactive Mode
Run the bot without arguments to enter an interactive interface with step-by-step prompts.
```bash
python -m bot.cli
```
*Example input inside interactive mode:*
- Symbol: BTCUSDT
- Side: BUY
- Order Type: MARKET
- Quantity: 0.1

### 2. CLI Mode
You can pass arguments directly for quick executions or automation.
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type LIMIT --qty 0.1 --price 60000
```
*Command line options:*
- `--symbol`: Trading symbol (e.g., BTCUSDT, ETHUSDT)
- `--side`: `BUY` or `SELL`
- `--type`: `MARKET`, `LIMIT`, or `STOP_MARKET`
- `--qty`: Order quantity (must be positive)
- `--price`: Price (Required if type is LIMIT or STOP_MARKET)

## Assumptions Made
1. **Time Synchronization**: The script uses a standard local machine timestamp for requests. If your system clock is wildly out of sync, Binance may reject the request indicating timestamp drift.
2. **Account Balances**: It assumes you have Testnet USDT to execute the requested operations.
3. **Logging Format**: Logs are stored continuously to `logs/trading_bot.log` and configured up to 5MB rotation buffers. Log outputs include API query params for debugging.
