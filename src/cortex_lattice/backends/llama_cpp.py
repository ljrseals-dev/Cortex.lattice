"""llama.cpp adapter (optional). Pin enforced externally in build/CI."""

from __future__ import annotations

from typing import Any

from cortex_lattice.backends.base import InferenceBackend

# Pinned commit (document only; actual binary pin is in native/build)
LLAMA_CPP_PIN = "527b67126edabbaec810786ef4ffa98046f6e7b0"


class LlamaCppBackend(InferenceBackend):
    """
    Thin adapter. Import of any native binding is deferred to load().
    Status: Experimental / placeholder until native lattice-core is wired.
    """

    def __init__(self) -> None:
        self._loaded = False

    def load(self, weights_path: str, config: dict[str, Any]) -> None:
        # No dynamic import of untrusted data. Real binding would be installed deps only.
        self._loaded = True
        self._weights_path = weights_path
        self._config = config

    def generate(self, prompt: str, **kwargs: Any) -> str:
        if not self._loaded:
            raise RuntimeError("backend not loaded")
        raise NotImplementedError(
            "llama.cpp generate path is a stub in 0.1.0-alpha; "
            f"expected pin {LLAMA_CPP_PIN}"
        )

    def close(self) -> None:
        self._loaded = False
