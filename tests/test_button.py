"""Test Owlet button platform."""
from __future__ import annotations

from unittest.mock import AsyncMock, patch

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from . import async_init_integration

BUTTON_ENTITY_ID = "button.owlet_baby_care_sock_acknowledge_alarm"


async def test_button_entity_exists(hass: HomeAssistant) -> None:
    """Ensure the acknowledge button is created."""
    await async_init_integration(
        hass, properties_fixture="update_properties_awake.json"
    )

    buttons = hass.states.async_all(Platform.BUTTON)
    assert len(buttons) == 1

    state = hass.states.get(BUTTON_ENTITY_ID)
    assert state is not None


async def test_button_press_triggers_acknowledge(hass: HomeAssistant) -> None:
    """Ensure pressing the button calls the pause alert command."""
    await async_init_integration(
        hass, properties_fixture="update_properties_awake.json"
    )

    with patch(
        "pyowletapi.sock.Sock.acknowledge_alert",
        AsyncMock(return_value=True),
    ) as mock_ack, patch(
        "homeassistant.components.owlet.button.OwletCoordinator.async_request_refresh",
        AsyncMock(return_value=None),
    ) as mock_refresh:
        await hass.services.async_call(
            Platform.BUTTON,
            "press",
            {"entity_id": BUTTON_ENTITY_ID},
            blocking=True,
        )

    assert mock_ack.await_count == 1
    assert mock_refresh.await_count == 1

