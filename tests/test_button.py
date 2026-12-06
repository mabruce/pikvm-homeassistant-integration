"""Tests for the PiKVM button platform."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.components.button import ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.pikvm.button import (
    ATX_LONG_PRESS_POWER_BUTTON_DESCRIPTION,
    ATX_PRESS_POWER_BUTTON_DESCRIPTION,
    ATX_PRESS_RESET_BUTTON_DESCRIPTION,
    BUTTON_ACTIONS,
    BUTTON_DESCRIPTIONS,
    PARALLEL_UPDATES,
    PiKVMButtonEntityDescription,
)
from custom_components.pikvm.const import DOMAIN


@pytest.fixture
def mock_button_entity_description():
    """Return a sample PiKVMButtonEntityDescription for testing."""
    return PiKVMButtonEntityDescription(
        key="test_button",
        translation_key="test_button",
        icon="mdi:test",
    )


class TestPiKVMButtonEntityDescription:
    """Tests for the PiKVMButtonEntityDescription dataclass."""

    def test_is_button_entity_description(self):
        """Verify it inherits from ButtonEntityDescription."""
        desc = PiKVMButtonEntityDescription(
            key="test",
            translation_key="test",
        )
        assert isinstance(desc, ButtonEntityDescription)

    def test_frozen_and_kw_only(self):
        """Verify the dataclass is frozen and kw_only."""
        desc = PiKVMButtonEntityDescription(
            key="test",
            translation_key="test",
        )
        with pytest.raises(Exception):
            desc.key = "new_key"

    def test_all_button_descriptions_are_valid(self):
        """Verify all BUTTON_DESCRIPTIONS use valid keys and translation_keys."""
        for desc in BUTTON_DESCRIPTIONS:
            assert desc.key is not None
            assert isinstance(desc.key, str)
            assert desc.translation_key is not None
            assert isinstance(desc.translation_key, str)


class TestButtonActions:
    """Tests for BUTTON_ACTIONS mapping."""

    def test_button_actions_has_all_buttons(self):
        """Verify all button keys have a corresponding action."""
        for desc in BUTTON_DESCRIPTIONS:
            assert desc.key in BUTTON_ACTIONS, (
                f"Button {desc.key} missing from BUTTON_ACTIONS"
            )

    def test_button_actions_mapping(self):
        """Verify BUTTON_ACTIONS maps to correct pikvm-aio power_action args."""
        assert BUTTON_ACTIONS["atx_press_power"] == "click"
        assert BUTTON_ACTIONS["atx_long_press_power"] == "long"
        assert BUTTON_ACTIONS["atx_press_reset"] == "reset"

    def test_button_actions_count(self):
        """Verify BUTTON_ACTIONS has exactly 3 entries."""
        assert len(BUTTON_ACTIONS) == 3


class TestButtonDescriptions:
    """Tests for BUTTON_DESCRIPTIONS."""

    def test_button_descriptions_count(self):
        """Verify exactly 3 button descriptions."""
        assert len(BUTTON_DESCRIPTIONS) == 3

    def test_all_descriptions_have_icons(self):
        """Verify all button descriptions have icons."""
        for desc in BUTTON_DESCRIPTIONS:
            assert desc.icon is not None
            assert desc.icon.startswith("mdi:")


class TestParallelUpdates:
    """Tests for PARALLEL_UPDATES setting."""

    def test_button_parallel_updates_is_zero(self):
        """Buttons should have PARALLEL_UPDATES = 0."""
        assert PARALLEL_UPDATES == 0


class TestButtonEntity:
    """Tests for the PiKVMButton entity class."""

    @pytest.mark.asyncio
    async def test_async_press_success(
        self,
        hass: HomeAssistant,
        mock_button_entity_description,
    ):
        """Test successful button press."""
        from custom_components.pikvm.button import PiKVMBUTTON

        mock_coordinator = MagicMock()
        mock_coordinator.client.power_action = AsyncMock(return_value=True)
        mock_coordinator.url = "https://pikvm.local"

        button = PiKVMBUTTON(mock_coordinator, "test_base", mock_button_entity_description)

        await button.async_press()

        mock_coordinator.client.power_action.assert_called_once_with("test_button")

    @pytest.mark.asyncio
    async def test_async_press_failure_logged(
        self,
        hass: HomeAssistant,
        mock_button_entity_description,
    ):
        """Test that button press failures are logged but not raised."""
        from custom_components.pikvm.button import PiKVMBUTTON

        mock_coordinator = MagicMock()
        mock_coordinator.client.power_action = AsyncMock(
            side_effect=Exception("API error")
        )
        mock_coordinator.url = "https://pikvm.local"

        button = PiKVMBUTTON(mock_coordinator, "test_base", mock_button_entity_description)

        # Should not raise
        await button.async_press()

        mock_coordinator.client.power_action.assert_called_once_with("test_button")

    @pytest.mark.asyncio
    async def test_async_press_unknown_action(
        self,
        hass: HomeAssistant,
        mock_button_entity_description,
    ):
        """Test that unknown button keys are handled gracefully."""
        from custom_components.pikvm.button import PiKVMBUTTON

        # Create a description with an unknown key
        unknown_desc = PiKVMButtonEntityDescription(
            key="unknown_button",
            translation_key="unknown_button",
        )

        mock_coordinator = MagicMock()
        mock_coordinator.client.power_action = AsyncMock(return_value=True)
        mock_coordinator.url = "https://pikvm.local"

        button = PiKVMBUTTON(mock_coordinator, "test_base", unknown_desc)

        # Should not raise, just log a warning
        await button.async_press()

        # power_action should NOT be called for unknown keys
        mock_coordinator.client.power_action.assert_not_called()


class TestATXButtonDescriptions:
    """Tests for specific ATX button descriptions."""

    def test_atx_press_power_description(self):
        """Verify ATX press power button description."""
        assert ATX_PRESS_POWER_BUTTON_DESCRIPTION.key == "atx_press_power"
        assert ATX_PRESS_POWER_BUTTON_DESCRIPTION.translation_key == "atx_press_power"
        assert ATX_PRESS_POWER_BUTTON_DESCRIPTION.icon == "mdi:power"

    def test_atx_long_press_power_description(self):
        """Verify ATX long press power button description."""
        assert ATX_LONG_PRESS_POWER_BUTTON_DESCRIPTION.key == "atx_long_press_power"
        assert ATX_LONG_PRESS_POWER_BUTTON_DESCRIPTION.translation_key == "atx_long_press_power"
        assert ATX_LONG_PRESS_POWER_BUTTON_DESCRIPTION.icon == "mdi:power-off"

    def test_atx_press_reset_description(self):
        """Verify ATX press reset button description."""
        assert ATX_PRESS_RESET_BUTTON_DESCRIPTION.key == "atx_press_reset"
        assert ATX_PRESS_RESET_BUTTON_DESCRIPTION.translation_key == "atx_press_reset"
        assert ATX_PRESS_RESET_BUTTON_DESCRIPTION.icon == "mdi:restart"
