"""Support for Owlet buttons."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import OwletCoordinator
from .entity import OwletBaseEntity


@dataclass(kw_only=True)
class OwletButtonEntityDescription(ButtonEntityDescription):
    """Represent the Owlet button entity description."""


BUTTONS: tuple[OwletButtonEntityDescription, ...] = (
    OwletButtonEntityDescription(
        key="acknowledge_alarm",
        translation_key="ack_alarm",
        icon="mdi:bell-check-outline",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Owlet buttons from config entry."""
    coordinators: list[OwletCoordinator] = list(
        hass.data[DOMAIN][config_entry.entry_id].values()
    )

    buttons: list[OwletAlarmButton] = []

    for coordinator in coordinators:
        buttons.extend(
            OwletAlarmButton(coordinator, description) for description in BUTTONS
        )

    async_add_entities(buttons)


class OwletAlarmButton(OwletBaseEntity, ButtonEntity):
    """Representation of the alarm acknowledge button."""

    entity_description: OwletButtonEntityDescription

    def __init__(
        self,
        coordinator: OwletCoordinator,
        description: OwletButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{self.sock.serial}-{description.key}"

    async def async_press(self) -> None:
        """Handle the button press."""
        await self.sock.acknowledge_alert()
        await self.coordinator.async_request_refresh()

