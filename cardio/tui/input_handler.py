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

    WASD alternatives are provided for systems where arrow keys may not work
    correctly due to OS, configuration, or keyboard differences.
    """

    # Navigation keys (asciimatics handles platform differences)
    UP = Screen.KEY_UP
    DOWN = Screen.KEY_DOWN
    LEFT = Screen.KEY_LEFT
    RIGHT = Screen.KEY_RIGHT

    # WASD alternative navigation keys
    W_LOWER = ord("w")
    W_UPPER = ord("W")
    A_LOWER = ord("a")
    A_UPPER = ord("A")
    S_LOWER = ord("s")
    S_UPPER = ord("S")
    D_LOWER = ord("d")
    D_UPPER = ord("D")

    # Action keys
    ENTER = 13  # ASCII carriage return - universal across platforms
    ESCAPE = Screen.KEY_ESCAPE

    # Alternative confirmation key (J) for systems where ENTER may not work
    J_LOWER = ord("j")
    J_UPPER = ord("J")

    # Character keys - explicit ord values for clarity
    C_LOWER = ord("c")
    C_UPPER = ord("C")
    I_LOWER = ord("i")
    I_UPPER = ord("I")

    # Future command keys (dummy placeholders)
    # Info key
    N_LOWER = ord("n")
    N_UPPER = ord("N")
    # Skills key
    K_LOWER = ord("k")
    K_UPPER = ord("K")
    # Menu/pause key
    M_LOWER = ord("m")
    M_UPPER = ord("M")
    # Help key
    H_LOWER = ord("h")
    H_UPPER = ord("H")

    # System/debug keys
    QUIT = ord("$")  # Hard quit
    DEBUG = ord("!")  # Enter debug mode

    # --- Navigation helper methods ---

    @classmethod
    def is_up(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is an upward navigation (UP arrow or W)."""
        return keycode in (cls.UP, cls.W_LOWER, cls.W_UPPER)

    @classmethod
    def is_down(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is a downward navigation (DOWN arrow or S)."""
        return keycode in (cls.DOWN, cls.S_LOWER, cls.S_UPPER)

    @classmethod
    def is_left(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is a leftward navigation (LEFT arrow or A)."""
        return keycode in (cls.LEFT, cls.A_LOWER, cls.A_UPPER)

    @classmethod
    def is_right(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is a rightward navigation (RIGHT arrow or D)."""
        return keycode in (cls.RIGHT, cls.D_LOWER, cls.D_UPPER)

    # --- Action helper methods ---

    @classmethod
    def is_confirm(cls, keycode: Optional[int]) -> bool:
        """Check if keycode is a confirmation action (UP, W, ENTER, or J)."""
        return keycode in (cls.UP, cls.W_LOWER, cls.W_UPPER, cls.ENTER, cls.J_LOWER, cls.J_UPPER)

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

    # --- Future command helper methods (placeholder implementations) ---

    @classmethod
    def is_info(cls, keycode: Optional[int]) -> bool:
        """Check if keycode triggers info action (N key). Placeholder for future implementation."""
        return keycode in (cls.N_LOWER, cls.N_UPPER)

    @classmethod
    def is_skills(cls, keycode: Optional[int]) -> bool:
        """Check if keycode triggers skills action (K key). Placeholder for future implementation."""
        return keycode in (cls.K_LOWER, cls.K_UPPER)

    @classmethod
    def is_menu(cls, keycode: Optional[int]) -> bool:
        """Check if keycode triggers menu/pause action (M key). Placeholder for future implementation."""
        return keycode in (cls.M_LOWER, cls.M_UPPER)

    @classmethod
    def is_help(cls, keycode: Optional[int]) -> bool:
        """Check if keycode triggers help action (H key). Placeholder for future implementation."""
        return keycode in (cls.H_LOWER, cls.H_UPPER)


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
    MENU = auto()
    CARD_INFO = auto()


# Input actions for each screen context
# Note: Alternative WASD navigation and J for confirm are always available
SCREEN_INPUTS: Dict[ScreenContext, List[InputAction]] = {
    ScreenContext.MAP: [
        InputAction("←/→/A/D", "Move cursor"),
        InputAction("↑/W/J/ENTER", "Select location"),
    ],
    ScreenContext.FIGHT_HAND: [
        InputAction("←/→/A/D", "Select card"),
        InputAction("↑/W/J/ENTER", "Play card"),
        InputAction("N", "Card info"),
        InputAction("C", "End turn"),
    ],
    ScreenContext.FIGHT_DECK_SELECT: [
        InputAction("←/→/A/D", "Select deck"),
        InputAction("↑/W/J/ENTER", "Draw from deck"),
    ],
    ScreenContext.FIGHT_PLACEMENT: [
        InputAction("←/→/A/D", "Move cursor"),
        InputAction("↓/S/J/ENTER", "Mark/Place"),
        InputAction("ESC", "Cancel"),
    ],
    ScreenContext.CARD_PICKER: [
        InputAction("←/→/↑/↓/WASD", "Navigate"),
        InputAction("J/ENTER", "Select"),
        InputAction("N", "Card info"),
    ],
    ScreenContext.CARD_CONFIRM: [
        InputAction("J/ENTER", "Confirm"),
        InputAction("ESC", "Cancel"),
    ],
    ScreenContext.MESSAGE: [
        InputAction("Any key", "Continue"),
    ],
    ScreenContext.MENU: [
        InputAction("M", "Continue"),
        InputAction("$", "Quit Game"),
    ],
    ScreenContext.CARD_INFO: [
        InputAction("N/ESC", "Close"),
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
