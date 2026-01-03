import operator
from typing import List, Literal, Optional
from asciimatics.screen import Screen
from .utils import get_keycode, dPos
from .card_primitives import (
    VisualState,
    redraw_card,
    shake_card,
    burn_card,
    show_card,
    BOX_WIDTH,
    BOX_PADDING_LEFT,
    BOX_HEIGHT,
    BOX_PADDING_TOP,
)
from cardio import Card, CardList
from .input_handler import Key, ScreenContext, show_legend, show_global_keys_hint
from .screen_manager import show_card_info


class CardPicker:
    def __init__(self, screen: Screen, cards: CardList) -> None:
        self.screen = screen
        self.cards = cards
        self.gross_width = BOX_WIDTH + BOX_PADDING_LEFT
        self.gross_height = BOX_HEIGHT + BOX_PADDING_TOP
        self.cardsperline = self.screen.width // self.gross_width

    def dpos_from_cardindex(self, idx: int) -> dPos:
        # FIXME Should this also accept a `Card`?
        x = (idx % self.cardsperline) * self.gross_width
        y = idx // self.cardsperline * self.gross_height
        assert (
            x < self.screen.width - self.gross_width
            and y < self.screen.height - self.gross_height
        )
        return dPos(x, y)

    def redraw(
        self,
        activecards: CardList,
        cursor: Optional[int] = None,
        marks: Optional[List[int]] = None,
        context: ScreenContext = ScreenContext.CARD_PICKER,
    ) -> None:
        # FIXME Would it be nicer if cursor was Card instead of int?
        activecards = activecards or self.cards
        marks = marks or []
        self.screen.clear_buffer(0, 0, 0)
        for i, card in enumerate(self.cards):
            if i == cursor:
                state = VisualState.CURSOR
            elif i in marks:
                state = VisualState.MARKED
            elif card not in activecards:
                state = VisualState.INACTIVE
            else:
                state = VisualState.NORMAL
            show_card(self.screen, card, self.dpos_from_cardindex(i), state)

        # Show input legend at bottom of screen
        show_legend(self.screen, context)
        show_global_keys_hint(self.screen)

        self.screen.refresh()

    def pick(
        self, activecards: Optional[CardList] = None, marks: Optional[List[int]] = None
    ) -> Card:
        def search(current_cursor: int, dir: Literal[1, -1], offset: int) -> int:
            if dir > 0:
                limit, within = len(self.cards), operator.lt
            else:
                limit, within = 0, operator.ge
            i = current_cursor + dir * offset
            while within(i, limit):
                if self.cards[i] in activecards:  # type:ignore
                    return i
                i += dir
            return current_cursor

        activecards = activecards or self.cards
        cursor = search(-1, 1, 1)
        while True:
            self.redraw(activecards, cursor, marks, ScreenContext.CARD_PICKER)
            keycode = get_keycode(self.screen)
            if keycode in (Key.ENTER, Key.J_LOWER, Key.J_UPPER):
                return self.cards[cursor]
            if Key.is_info(keycode):
                # Show info for the currently highlighted card
                show_card_info(self.cards[cursor])
            if Key.is_left(keycode):
                cursor = search(cursor, -1, 1)
            if Key.is_right(keycode):
                cursor = search(cursor, 1, 1)
            if Key.is_down(keycode):
                cursor = search(cursor, 1, self.cardsperline)
            if Key.is_up(keycode):
                cursor = search(cursor, -1, self.cardsperline)

    def confirm(self, card: Card, activecards: Optional[CardList] = None) -> bool:
        activecards = activecards or self.cards
        self.redraw(activecards, self.cards.index(card), context=ScreenContext.CARD_CONFIRM)
        while True:
            keycode = get_keycode(self.screen)
            if keycode in (Key.ENTER, Key.J_LOWER, Key.J_UPPER):
                return True
            if Key.is_cancel(keycode):
                return False

    def shake_card(self, card: Card) -> None:
        pos = self.dpos_from_cardindex(self.cards.index(card))
        redraw_card(self.screen, card, pos)
        shake_card(self.screen, card, pos, "h")

    def burn_card(self, card: Card) -> None:
        pos = self.dpos_from_cardindex(self.cards.index(card))
        burn_card(self.screen, pos)
