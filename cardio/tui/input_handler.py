"""Cross-platform input handling and legend display for TUI screens.

This module provides:
1. Explicit key code definitions that work across Linux, macOS, and Windows
2. Input action definitions for each screen context
3. Legend rendering utilities for displaying available inputs
"""

from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto
from typing import Dict, List, NamedTuple, Optional
from asciimatics.screen import Screen

from .constants import Color
from .utils import dPos, show_text


# --- Cross-platform Key Definitions ---
# These key codes are explicit and work consistently across platforms.
# Arrow keys and special keys use asciimatics Screen constants which handle
# platform differences internally.


class Key:
    """Cross-platform key code definitions.

    Arrow keys and function keys use asciimatics constants which internally
    handle platform differences between Linux, macOS, and Windows.
    Character keys use explicit ord() values.
    """

    # Navigation keys (asciimatics handles platform differences)
    UP = Screen.KEY_UP
    DOWN = Screen.KEY_DOWN
    LEFT = Screen.KEY_LEFT
    RIGHT = Screen.KEY_RIGHT

    # Action keys
    ENTER = 13  # ASCII carriage return - universal across platforms
    ESCAPE = Screen.KEY_ESCAPE

    # Character keys - explicit ord values for clarity
    C_LOWER = ord("c")
    C_UPPER = ord("C")
    I_LOWER = ord("i")
    I_UPPER = ord("I")

    # System/debug keys
    QUIT = ord("$")  # Hard quit
    DEBUG = ord("!")  # Enter debug mode

    @classmethod
    def is_confirm(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is a confirmation action (UP or ENTER)."""
        return keycode in (cls.UP, cls.ENTER)

    @classmethod
    def is_continue(cls, keycode: Optional[int]) -> bool:
        """Check if keycode triggers continue action (C key)."""
        return keycode in (cls.C_LOWER, cls.C_UPPER)

    @classmethod
    def is_inventory(cls, keycode: Optional[int]) -> bool:
        """Check if keycode triggers inventory action (I key)."""
        return keycode in (cls.I_LOWER, cls.I_UPPER)

    @classmethod
    def is_cancel(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is a cancel action (ESCAPE)."""
        return keycode == cls.ESCAPE


# --- Input Actions and Labels ---


class InputAction(NamedTuple):
    """Represents an available input action with its display label."""

    key_label: str  # Human-readable key label (e.g., "ENTER", "←/→")
    description: str  # What the action does


class ScreenContext(Enum):
    """Available screen contexts for input legends."""

    MAP = auto()
    FIGHT_HAND = auto()
    FIGHT_DECK_SELECT = auto()
    FIGHT_PLACEMENT = auto()
    CARD_PICKER = auto()
    CARD_CONFIRM = auto()
    MESSAGE = auto()


# Input actions for each screen context
SCREEN_INPUTS: Dict[ScreenContext, List[InputAction]] = {
    ScreenContext.MAP: [
        InputAction("←/→", "Move cursor"),
        InputAction("↑/ENTER", "Select location"),
    ],
    ScreenContext.FIGHT_HAND: [
        InputAction("←/→", "Select card"),
        InputAction("↑/ENTER", "Play card"),
        InputAction("C", "End turn"),
    ],
    ScreenContext.FIGHT_DECK_SELECT: [
        InputAction("←/→", "Select deck"),
        InputAction("↑/ENTER", "Draw from deck"),
    ],
    ScreenContext.FIGHT_PLACEMENT: [
        InputAction("←/→", "Move cursor"),
        InputAction("↓/ENTER", "Mark/Place"),
        InputAction("ESC", "Cancel"),
    ],
    ScreenContext.CARD_PICKER: [
        InputAction("←/→/↑/↓", "Navigate"),
        InputAction("ENTER", "Select"),
    ],
    ScreenContext.CARD_CONFIRM: [
        InputAction("ENTER", "Confirm"),
        InputAction("ESC", "Cancel"),
    ],
    ScreenContext.MESSAGE: [
        InputAction("Any key", "Continue"),
    ],
}


@dataclass
class LegendConfig:
    """Configuration for legend display positioning and styling."""

    position: str = "bottom"  # "bottom", "top", or "right"
    margin: int = 1  # Distance from edge
    separator: str = "  │  "  # Separator between actions
    color: Color = Color.GRAY


def render_legend_text(context: ScreenContext, separator: str = "  │  ") -> str:
    """Render the legend text for a given context.

    Args:
        context: The screen context to render legend for
        separator: String to separate action items

    Returns:
        Formatted legend string
    """
    actions = SCREEN_INPUTS.get(context, [])
    if not actions:
        return ""

    parts = [f"[{action.key_label}] {action.description}" for action in actions]
    return separator.join(parts)


def show_legend(
    screen: Screen,
    context: ScreenContext,
    config: Optional[LegendConfig] = None,
) -> None:
    """Display the input legend for a given screen context.

    The legend is rendered at the bottom of the screen by default, which
    keeps it out of the way of the main TUI content while remaining visible.

    Args:
        screen: The asciimatics screen to render to
        context: The screen context determining which inputs to show
        config: Optional configuration for legend positioning/styling
    """
    if config is None:
        config = LegendConfig()

    legend_text = render_legend_text(context, config.separator)
    if not legend_text:
        return

    # Calculate position based on config
    if config.position == "bottom":
        x = config.margin
        y = screen.height - 1 - config.margin
    elif config.position == "top":
        x = config.margin
        y = config.margin
    else:  # "right"
        x = screen.width - len(legend_text) - config.margin
        y = screen.height - 1 - config.margin

    # Clear the legend area first to avoid overlapping with previous content
    screen.print_at(
        " " * (screen.width - 2 * config.margin),
        config.margin,
        y,
        colour=Color.BLACK.value,
    )

    show_text(screen, dPos(x, y), legend_text, config.color)


def show_global_keys_hint(screen: Screen, y_offset: int = 2) -> None:
    """Show hint about global keys (quit and debug) at bottom right.

    Args:
        screen: The asciimatics screen
        y_offset: Lines from bottom for the hint
    """
    hint = "[$] Quit"
    x = screen.width - len(hint) - 1
    y = screen.height - y_offset
    show_text(screen, dPos(x, y), hint, Color.GRAY)
