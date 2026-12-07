"""Chat helper around LatticeEngine."""

from __future__ import annotations

from cortex_lattice.runtime.engine import LatticeEngine


def run_chat_turn(engine: LatticeEngine, user_message: str) -> str:
    return engine.chat(user_message)
