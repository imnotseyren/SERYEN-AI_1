"""
SERYEN AI — Core Package

Contains SERYEN's identity, instructions,
and response engine.
"""

from core.identity import AI_NAME, MOTTO, PURPOSE
from core.instructions import SYSTEM_INSTRUCTIONS
from core.response_engine import (
    get_system_prompt,
    get_response_configuration,
)

__all__ = [
    "AI_NAME",
    "MOTTO",
    "PURPOSE",
    "SYSTEM_INSTRUCTIONS",
    "get_system_prompt",
    "get_response_configuration",
]