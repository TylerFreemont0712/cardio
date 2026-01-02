"""OpenAI API integration for card name generation.

This module uses the OpenAI API v1.0+ to generate card names based on card attributes.
The API key should be set via the OPENAI_API_KEY environment variable.
"""

import os
from typing import List, Optional
import random
from openai import OpenAI

# Initialize the OpenAI client (v1.0+ API)
# The client automatically reads OPENAI_API_KEY from environment
_api_key = os.environ.get("OPENAI_API_KEY")
assert _api_key, "Please set the OPENAI_API_KEY environment variable."
client = OpenAI(api_key=_api_key)

query_blueprint = """\
I'm developing a card game where cards have different attributes and looking to name some new cards.


EXAMPLES:
Card(name='1', power=0, health=1, costs_fire=0, costs_spirits=0, has_spirits=1, has_fire=1, skills=[]) -> ANSWER: 1: Hamster [small, weak, cheap, non-skilled]
Card(name='2', power=1, health=2, costs_fire=1, costs_spirits=0, has_spirits=1, has_fire=1, skills=[skills.Spines]) -> ANSWER: 2: Porcupine [small, low power/health, spines]
Card(name='3', power=6, health=4, costs_fire=3, costs_spirits=0, has_spirits=1, has_fire=1, skills=[]) -> ANSWER: 3: Grizzly Bear [very strong, quite expensive]
Card(name='4', power=1, health=4, costs_fire=2, costs_spirits=0, has_spirits=1, has_fire=1, skills=[]) -> ANSWER: 4: Armadillo [low power, high health, no skills]
Card(name='5', power=0, health=1, costs_fire=1, costs_spirits=0, has_spirits=10, has_fire=1, skills=[]) -> ANSWER: 5: Unicorn [highly spirited]


TASK: Suggest a name for the following cards:
{}

RULES:
- The name must have no more than 12 characters.
- Use only normal animal names. Names of other cards in the game are: Hamster, Koala, Porcupine, Lynx, Weasel, Church Mouse.
- Take the attribute values (and their min/max) and the skill names into account and suggest a name that fits with the overall character of a card.
- Keep in mind the min max values per attribute and relate to these as well: power: [0-10], health: [1-10], costs_fire: [0-6], costs_spirits: [0-8], has_spirits: [0-8], has_fire: [0-6], and a card can have up to 6 skills.
- Answer only with the number and the name for each card and a short explanation, nothing else.
- The explanation should argue how the name is related to the card's attributes and skills.
- Do NOT use any of the skill names in the name of the card.
- Make sure the name is not any of these: {}
"""


def query_openai(cards_str: str, existing_names: Optional[List[str]] = None) -> str:
    """Query OpenAI API to generate card names based on card attributes.

    Args:
        cards_str: String representation of cards to name
        existing_names: Optional list of existing card names to avoid duplicates

    Returns:
        The model's response containing suggested card names
    """
    existing_names = existing_names or []
    # Take a random sample if there are too many existing names:
    namestr = ", ".join(random.sample(existing_names, min(250, len(existing_names))))

    # OpenAI v1.0+ API: use client.chat.completions.create()
    chat_completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": query_blueprint.format(cards_str, namestr)}
        ],
    )
    return chat_completion.choices[0].message.content
