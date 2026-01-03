"""Cardio - A roguelike deck-building card game.

This module configures logging to write to a file to prevent TUI interference.
"""
import logging
import os

# Configure logging for all cardio modules to write to a file
# This prevents debug/info messages from interfering with the TUI
_log_dir = os.path.join(os.path.expanduser("~"), ".cardio")
os.makedirs(_log_dir, exist_ok=True)
_log_file = os.path.join(_log_dir, "cardio.log")

# Configure the root logger to use file output and suppress console output
# This catches any logging calls from submodules that use logging.debug() directly
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[logging.FileHandler(_log_file, mode="a", encoding="utf-8")],
    force=True,  # Override any existing configuration
)

from .skills import Skill
from .card import Card, CardList
from .fightcard import FightCard
from .deck import Deck, FightDecks
from .grid import Grid, GridPos, GridPosAndCard
from .fightvnc import FightVnC
from .human_player import HumanPlayer