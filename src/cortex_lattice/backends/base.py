"""Backend interfaces. Domain logic never imports llama.cpp / torch directly."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class InferenceBackend(ABC):
    @abstractmethod
    def load(self, weights_path: str, config: dict[str, Any]) -> None:
        ...

    @abstractmethod
    def generate(self, prompt: str, **kwargs: Any) -> str:
        ...

    @abstractmethod
    def close(self) -> None:
        ...


class CalibrationBackend(ABC):
    @abstractmethod
    def calibrate(self, samples: list[str], **kwargs: Any) -> dict[str, Any]:
        ...
