# BTC Trading Engine – Home Assistant integration

This repository contains the Home Assistant custom integration for the BTC Trading Engine app.

## Requirements

- Home Assistant 2024.1.0 or newer.
- The separate BTC Trading Engine app must be running and its read-only API reachable.
- Default API port: 8100.

## Installation

Install this repository through Home Assistant Marketplace as an integration. Restart Home Assistant if requested, then add **BTC Trading Engine** under Settings → Devices & services.

## Configuration

Enter the hostname or IP address of the Home Assistant host running the app, and API port `8100`.

Example:
- Host: `192.168.20.250`
- Port: `8100`

The integration reads `/api/status` and creates sensors for BTC/EUR price,
signal, paper portfolio value, paper P/L, cash, BTC holdings, RSI, indicator
filters, engine health, data age, filter diagnostics, and actual candle close
timestamps. Version 0.2.0 also exposes the market regime, strategy, active
position, and regime explanation. When the engine reports invalid or stale data, market sensors are
marked unavailable while diagnostic sensors remain available.

This integration only reads the app's status API. It does not place cryptocurrency orders or enable live trading.
