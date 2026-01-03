import atexit
from typing import Optional
import time
from asciimatics.screen import Screen
from asciimatics.renderers import FigletText
from .utils import splash_message, wait_for_any_key
from .input_handler import ScreenContext, show_legend, show_global_keys_hint
from .screen_manager import get_screen_manager, show_menu, show_card_info


class TUIBaseMixin:
    """Base mixin for TUI views providing screen management and common utilities.

    Uses a centralized ScreenManager to ensure proper screen transitions and
    state preservation across views. The screen manager maintains a single
    screen instance that is shared across all views.
    """

    def __init__(
        self, description: Optional[str] = None, debug: bool = False, *args, **kwargs
    ) -> None:
        super().__init__(*args, **kwargs)
        self.debug = debug
        self._screen_manager = get_screen_manager()
        self.screen = self._screen_manager.screen

        # Validate screen resolution
        if self.screen.height < 52 or self.screen.width < 160:
            self._screen_manager.close()
            raise RuntimeError(
                "Screen resolution must be at least 160x52 (WxH). "
                f"Yours is {self.screen.width}x{self.screen.height}."
            )

        # Ensure screen is ready for this view
        self._prepare_screen()

        if description:
            self.message(description)

    def _prepare_screen(self) -> None:
        """Prepare the screen for this view by clearing and refreshing."""
        self.screen = self._screen_manager.ensure_open()
        self.screen.clear_buffer(0, 0, 0)
        self.screen.refresh()

    def close(self) -> None:
        """Close this view and prepare for the next.

        Note: This does not close the screen itself, as the screen manager
        maintains the screen lifecycle. Instead, it ensures the screen is
        in a clean state for the next view.
        """
        # Clear the screen to prepare for the next view
        self.screen.clear_buffer(0, 0, 0)
        self.screen.refresh()

    def message(self, msg: str) -> None:
        """Display a message for the user and wait for any key."""
        # Save current state before showing message
        self._screen_manager.save_state()

        self.screen.clear_buffer(0, 0, 0)
        if len(msg) > 10:
            # Long messages are displayed normally:
            splash_message(self.screen, msg)
            # Show legend and hint for message screens
            show_legend(self.screen, ScreenContext.MESSAGE)
            show_global_keys_hint(self.screen)
            self.screen.refresh()
            wait_for_any_key(self.screen)
        else:
            # Short messages are displayed in big letters and without waiting for a key:
            # (This is mostly a gimmick for the fight location.)
            figlet = str(FigletText(msg, "doh"))
            splash_message(self.screen, figlet)
            self.screen.refresh()
            time.sleep(0.1)

        # Restore previous state after message
        self._screen_manager.restore_state()

    def show_menu(self) -> bool:
        """Show the game menu overlay.

        Returns:
            True if user chose to continue, False if user chose to quit.
        """
        return show_menu()

    def show_card_info(self, card) -> None:
        """Show detailed information about a card.

        Args:
            card: A Card or FightCard object to display info for.
        """
        show_card_info(card)

    def error(self, msg: str) -> None:
        """Display a message and then close the view also. `error` is expected to be
        used as the final interaction with this view.
        """
        self.message(msg)
        self.close()
