from datetime import timedelta
import logging
import aiohttp
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed

from .value import get_nested_value

_LOGGER = logging.getLogger(__name__)
DIAGNOSTIC_KEYS = {
    "engine_status",
    "last_successful_analysis_at",
    "last_error",
    "data_valid",
    "data_age_seconds",
    "filter_reason",
    "market_regime",
    "strategy",
    "position",
}

async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities):
    host, port = entry.data[CONF_HOST], entry.data[CONF_PORT]
    session = async_get_clientsession(hass)
    url = f"http://{host}:{port}/api/status"
    async def async_update_data():
        try:
            async with session.get(url, timeout=10) as response:
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Cannot read BTC Trading Engine status: {err}") from err
    coordinator = DataUpdateCoordinator(hass, _LOGGER, name="BTC Trading Engine", config_entry=entry,
        update_method=async_update_data, update_interval=timedelta(seconds=60))
    await coordinator.async_config_entry_first_refresh()
    async_add_entities([
        BtcEngineSensor(coordinator,"price_eur","BTC koers","EUR","mdi:bitcoin"),
         BtcEngineSensor(coordinator,"signal","Trading signaal",None,"mdi:chart-line"),
         BtcEngineSensor(coordinator,"market_regime","Marktregime",None,"mdi:chart-areaspline"),
         BtcEngineSensor(coordinator,"strategy","Strategie",None,"mdi:strategy"),
         BtcEngineSensor(coordinator,"position","Actieve positie",None,"mdi:wallet-outline"),
        BtcEngineSensor(coordinator,"equity_eur","Paper portefeuille","EUR","mdi:wallet"),
        BtcEngineSensor(coordinator,"pnl_eur","Paper resultaat","EUR","mdi:cash"),
        BtcEngineSensor(coordinator,"pnl_percent","Paper resultaat percentage","%","mdi:percent"),
        BtcEngineSensor(coordinator,"cash_eur","Paper cash","EUR","mdi:cash-multiple"),
         BtcEngineSensor(coordinator,"btc","Paper BTC","BTC","mdi:bitcoin"),
         BtcEngineSensor(coordinator,"total_pnl_eur","Totale winst/verlies","EUR","mdi:cash-plus"),
        BtcEngineSensor(coordinator,"rsi14","RSI 14",None,"mdi:chart-bell-curve",("four_hour","rsi14")),
        BtcEngineSensor(coordinator,"ema20","EMA 20","EUR","mdi:chart-line",("four_hour","ema20")),
        BtcEngineSensor(coordinator,"ema50","EMA 50","EUR","mdi:chart-line",("four_hour","ema50")),
        BtcEngineSensor(coordinator,"ema200","EMA 200","EUR","mdi:chart-line",("four_hour","ema200")),
        BtcEngineSensor(coordinator,"macd","MACD",None,"mdi:chart-bell-curve",("four_hour","macd")),
        BtcEngineSensor(coordinator,"macd_signal","MACD signaallijn",None,"mdi:chart-bell-curve",("four_hour","macd_signal")),
        BtcEngineSensor(coordinator,"daily_trend","Dagtrend positief",None,"mdi:trending-up",("daily","trend_ok")),
        BtcEngineSensor(coordinator,"daily_ema50","Dag EMA 50","EUR","mdi:chart-line",("daily","ema50")),
        BtcEngineSensor(coordinator,"daily_ema200","Dag EMA 200","EUR","mdi:chart-line",("daily","ema200")),
        BtcEngineSensor(coordinator,"closed_4h_candle_closed_at","Laatste gesloten 4-uurs candle",None,"mdi:clock-check"),
        BtcEngineSensor(coordinator,"closed_daily_candle_closed_at","Laatste gesloten dagcandle",None,"mdi:clock-check"),
        BtcEngineSensor(coordinator,"engine_status","Engine status",None,"mdi:engine"),
        BtcEngineSensor(coordinator,"last_successful_analysis_at","Laatste succesvolle analyse",None,"mdi:check-circle"),
        BtcEngineSensor(coordinator,"last_error","Laatste engine-fout",None,"mdi:alert-circle"),
        BtcEngineSensor(coordinator,"data_valid","Marktdata geldig",None,"mdi:database-check"),
        BtcEngineSensor(coordinator,"data_age_seconds","Leeftijd marktdata","s","mdi:clock-alert"),
        BtcEngineSensor(coordinator,"daily_trend_filter","Dagtrend filter",None,"mdi:filter",("signal_filters","daily_trend_ok")),
        BtcEngineSensor(coordinator,"four_hour_momentum_filter","4-uurs momentumfilter",None,"mdi:filter",("signal_filters","four_hour_momentum_ok")),
         BtcEngineSensor(coordinator,"rsi_filter","RSI-filter",None,"mdi:filter",("filter_diagnostics","all_filters","rsi_in_entry_range")),
        BtcEngineSensor(coordinator,"cash_filter","Cash beschikbaar",None,"mdi:cash-check",("signal_filters","has_cash_for_buy")),
        BtcEngineSensor(coordinator,"btc_filter","BTC beschikbaar",None,"mdi:bitcoin",("signal_filters","has_btc_for_sell")),
        BtcEngineSensor(coordinator,"filter_reason","Filterreden",None,"mdi:filter-variant",("filter_diagnostics","reason_code")),
        BtcEngineSensor(coordinator,"last_signal","Laatste BUY/SELL",None,"mdi:history",("last_signal",)),
        BtcEngineSensor(coordinator,"last_signal_at","Tijd laatste BUY/SELL",None,"mdi:clock-outline",("last_signal_at",)),
        BtcEngineSensor(coordinator,"last_trade_side","Laatste papertransactie",None,"mdi:swap-horizontal",("last_trade","side")),
        BtcEngineSensor(coordinator,"last_trade_price","Prijs laatste papertransactie","EUR","mdi:currency-eur",("last_trade","price")),
    ])

class BtcEngineSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    def __init__(self, coordinator, key, name, unit, icon, path=None):
        super().__init__(coordinator)
        self.key, self.path = key, path or (key,)
        self._attr_name, self._attr_native_unit_of_measurement, self._attr_icon = name, unit, icon
        self._attr_unique_id = f"btc_trading_engine_{key}"
    @property
    def native_value(self):
        return get_nested_value(self.coordinator.data, self.path)

    @property
    def available(self):
        if not self.coordinator.last_update_success:
            return False
        if self.key in DIAGNOSTIC_KEYS:
            return True
        return self.coordinator.data.get("data_valid", True) is True
    @property
    def extra_state_attributes(self):
        data = self.coordinator.data
        return {"reason":data.get("reason"),"last_signal_reason":data.get("last_signal_reason"),
            "updated_at":data.get("updated_at"),"last_analysis_at":data.get("last_analysis_at"),
            "last_signal_at":data.get("last_signal_at"),"signal_filters":data.get("signal_filters"),
            "daily":data.get("daily"),"four_hour":data.get("four_hour"),"last_trade":data.get("last_trade"),
            "filter_diagnostics":data.get("filter_diagnostics"),
            "engine_status":data.get("engine_status"),
            "last_successful_analysis_at":data.get("last_successful_analysis_at"),
            "last_error":data.get("last_error"),
            "data_valid":data.get("data_valid"),
            "data_age_seconds":data.get("data_age_seconds"),
            "poll_seconds":data.get("poll_seconds"),"paper_trading":data.get("paper_trading"),
            "market_regime":data.get("market_regime"),"regime_reason":data.get("regime_reason"),
            "strategy":data.get("strategy"),"position":data.get("position")}
