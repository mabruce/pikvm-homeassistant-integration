"""Platform for PiKVM button integration."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PiKVMConfigEntry
from .coordinator import PiKVMDataUpdateCoordinator
from .entity import (
    PiKVMEntity,
    async_cleanup_stale_entities,
)
from .utils import get_unique_id_base

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class PiKVMButtonEntityDescription(ButtonEntityDescription):
    """Describes a PiKVM button entity."""


ATX_PRESS_POWER_BUTTON_DESCRIPTION = PiKVMButtonEntityDescription(
    key="atx_press_power",
    translation_key="atx_press_power",
    icon="mdi:power",
)

ATX_LONG_PRESS_POWER_BUTTON_DESCRIPTION = PiKVMButtonEntityDescription(
    key="atx_long_press_power",
    translation_key="atx_long_press_power",
    icon="mdi:power-off",
)

ATX_PRESS_RESET_BUTTON_DESCRIPTION = PiKVMButtonEntityDescription(
    key="atx_press_reset",
    translation_key="atx_press_reset",
    icon="mdi:restart",
)


# Map button keys to pikvm-aio power_action arguments
BUTTON_ACTIONS: dict[str, str] = {
    "atx_press_power": "click",
    "atx_long_press_power": "long",
    "atx_press_reset": "reset",
}

BUTTON_DESCRIPTIONS: tuple[PiKVMButtonEntityDescription, ...] = (
    ATX_PRESS_POWER_BUTTON_DESCRIPTION,
    ATX_LONG_PRESS_POWER_BUTTON_DESCRIPTION,
    ATX_PRESS_RESET_BUTTON_DESCRIPTION,
)


class PiKVMBUTTON(PiKVMEntity, ButtonEntity):
    """Representation of a PiKVM button."""

    entity_description: PiKVMButtonEntityDescription

    async def async_press(self) -> None:
        """Press the button."""
        action = BUTTON_ACTIONS.get(self.entity_description.key)
        if action is None:
            _LOGGER.warning("Unknown button action for %s", self.entity_description.key)
            return
        try:
            await self.coordinator.client.power_action(action)
        except Exception:  # noqa: BLE001
            _LOGGER.debug(
                "Failed to press %s button on %s",
                self.entity_description.key,
                self.coordinator.url,
            )


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: PiKVMConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up PiKVM buttons from a config entry."""
    _LOGGER.debug("Setting up PiKVM buttons from config entry")
    coordinator: PiKVMDataUpdateCoordinator = config_entry.runtime_data
    unique_id_base = get_unique_id_base(config_entry, coordinator)

    buttons = [
        PiKVMBUTTON(coordinator, unique_id_base, description)
        for description in BUTTON_DESCRIPTIONS
    ]

    async_cleanup_stale_entities(
        hass, config_entry, "button", unique_id_base, {b.unique_id for b in buttons}
    )

    async_add_entities(buttons)
    _LOGGER.debug("PiKVM buttons added to Home Assistant")
