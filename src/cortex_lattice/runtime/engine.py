"""Lattice Engine — runtime entry (minimal for 0.1.0-alpha)."""

from __future__ import annotations

from typing import Any

from cortex_lattice.backends.base import InferenceBackend


class LatticeEngine:
    def __init__(self, backend: InferenceBackend) -> None:
        self.backend = backend

    def load_bundle_weights(self, weights_path: str, config: dict[str, Any] | None = None) -> None:
        self.backend.load(weights_path, config or {})

    def chat(self, prompt: str, **kwargs: Any) -> str:
        return self.backend.generate(prompt, **kwargs)

    def close(self) -> None:
        self.backend.close()
