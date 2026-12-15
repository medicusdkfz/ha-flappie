"""The Flappie integration (inoffiziell)."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FlappieApiClient, FlappieApiError, FlappieAuthError
from .const import CONF_ENABLE_HEALTH_TRACKING
from .coordinator import FlappieCoordinator

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.DATE,
    Platform.EVENT,
    Platform.IMAGE,
    Platform.LOCK,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]

type FlappieConfigEntry = ConfigEntry[FlappieCoordinator]


def health_tracking_enabled(entry: FlappieConfigEntry) -> bool:
    """Ob die lokalen Gesundheits-Entitäten angelegt werden.

    Nachträgliche Änderungen über den Options-Flow haben Vorrang vor der
    beim Setup getroffenen Wahl.
    """
    return entry.options.get(
        CONF_ENABLE_HEALTH_TRACKING,
        entry.data.get(CONF_ENABLE_HEALTH_TRACKING, True),
    )


@callback
def _async_remove_health_entities(
    hass: HomeAssistant, entry: FlappieConfigEntry
) -> None:
    """Registry-Einträge der Gesundheits-Entitäten entfernen.

    Ohne das blieben sie nach dem Deaktivieren als dauerhaft
    "nicht verfügbar" zurück. Alle Health-unique_ids enthalten "health",
    kein anderer Entitäts-Schlüssel tut das.
    """
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if "health" in (entity.unique_id or ""):
            registry.async_remove(entity.entity_id)


async def _async_update_listener(
    hass: HomeAssistant, entry: FlappieConfigEntry
) -> None:
    """Optionen geändert: Entry neu laden."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_setup_entry(hass: HomeAssistant, entry: FlappieConfigEntry) -> bool:
    """Set up Flappie from a config entry."""
    api = FlappieApiClient(
        async_get_clientsession(hass),
        entry.data[CONF_EMAIL],
        entry.data[CONF_PASSWORD],
    )
    try:
        await api.async_login()
    except FlappieAuthError as err:
        raise ConfigEntryAuthFailed from err
    except FlappieApiError as err:
        raise ConfigEntryNotReady from err

    coordinator = FlappieCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    if not health_tracking_enabled(entry):
        _async_remove_health_entities(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FlappieConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
