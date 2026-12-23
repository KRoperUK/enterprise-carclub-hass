"""Diagnostics support for the enterprise_carclub integration."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

# Credentials, tokens and personal data: the member ID (username, and the entry title built
# from it), the home search coordinates and vehicle licence plates.
TO_REDACT = {
    CONF_PASSWORD,
    "token",
    "authorization_token",
    "login_token",
    CONF_USERNAME,
    "title",
    CONF_LATITUDE,
    CONF_LONGITUDE,
    "plate",
}


REDACTED = "**REDACTED**"


def _redacted(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: (REDACTED if key in TO_REDACT else _redacted(item)) for key, item in value.items()}
    if isinstance(value, list):
        return [_redacted(item) for item in value]
    return value


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """Return diagnostics for a config entry (credentials and personal data redacted)."""
    coordinator = entry.runtime_data
    data = getattr(coordinator, "data", None)
    devices: list[dict[str, Any]] = []
    registry = dr.async_get(hass)
    for device_entry in dr.async_entries_for_config_entry(registry, entry.entry_id):
        devices.append(
            {
                # The device name is built from the member ID, like the entry title.
                "name": REDACTED,
                "manufacturer": device_entry.manufacturer,
                "model": device_entry.model,
            }
        )
    return {
        "entry": _redacted(
            {
                "title": entry.title,
                CONF_USERNAME: entry.data.get(CONF_USERNAME),
                "options": dict(entry.options),
            }
        ),
        "data": _redacted(data),
        "devices": devices,
    }
