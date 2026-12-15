"""Config flow for the Flappie integration."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FlappieApiClient, FlappieApiError, FlappieAuthError
from .const import CONF_ENABLE_HEALTH_TRACKING, DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_EMAIL): str,
        vol.Required(CONF_PASSWORD): str,
    }
)

STEP_OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_ENABLE_HEALTH_TRACKING, default=True): bool,
    }
)

STEP_REAUTH_SCHEMA = vol.Schema({vol.Required(CONF_PASSWORD): str})


class FlappieConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the Flappie config flow."""

    VERSION = 1
    _pending_entry_data: dict[str, Any]

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> FlappieOptionsFlow:
        """Options-Flow: Gesundheits-Tracking nachträglich umschalten."""
        return FlappieOptionsFlow()

    async def _async_validate(self, email: str, password: str) -> str | None:
        """Try to log in; return an error key or None."""
        api = FlappieApiClient(async_get_clientsession(self.hass), email, password)
        try:
            await api.async_login()
        except FlappieAuthError:
            return "invalid_auth"
        except FlappieApiError:
            return "cannot_connect"
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Unexpected error validating Flappie credentials")
            return "unknown"
        return None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Initial step: ask for credentials."""
        errors: dict[str, str] = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip().lower()
            await self.async_set_unique_id(email)
            self._abort_if_unique_id_configured()
            error = await self._async_validate(email, user_input[CONF_PASSWORD])
            if error is None:
                self._pending_entry_data = {
                    CONF_EMAIL: email,
                    CONF_PASSWORD: user_input[CONF_PASSWORD],
                }
                return await self.async_step_options()
            errors["base"] = error
        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors
        )

    async def async_step_options(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask whether to enable local health tracking."""
        if user_input is not None:
            return self.async_create_entry(
                title=self._pending_entry_data[CONF_EMAIL],
                data={
                    **self._pending_entry_data,
                    CONF_ENABLE_HEALTH_TRACKING: user_input[
                        CONF_ENABLE_HEALTH_TRACKING
                    ],
                },
            )
        return self.async_show_form(
            step_id="options", data_schema=STEP_OPTIONS_SCHEMA
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle reauth when the stored password stops working."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new password."""
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            error = await self._async_validate(
                entry.data[CONF_EMAIL], user_input[CONF_PASSWORD]
            )
            if error is None:
                return self.async_update_reload_and_abort(
                    entry,
                    data={**entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]},
                )
            errors["base"] = error
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=STEP_REAUTH_SCHEMA,
            description_placeholders={CONF_EMAIL: entry.data[CONF_EMAIL]},
            errors=errors,
        )


class FlappieOptionsFlow(OptionsFlow):
    """Gesundheits-Tracking nachträglich ein- oder ausschalten."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(
            CONF_ENABLE_HEALTH_TRACKING,
            self.config_entry.data.get(CONF_ENABLE_HEALTH_TRACKING, True),
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_ENABLE_HEALTH_TRACKING, default=current
                    ): bool,
                }
            ),
        )
