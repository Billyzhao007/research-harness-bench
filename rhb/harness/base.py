from __future__ import annotations

from abc import ABC, abstractmethod

from rhb.tasks.schema import HarnessConfig, ResearchTask, TaskTrace


class BaseHarness(ABC):
    name: str = "base"

    def __init__(self, config: HarnessConfig | None = None) -> None:
        self.config = config or HarnessConfig()

    @abstractmethod
    def run_task(self, task: ResearchTask, *, model: str) -> TaskTrace:
        raise NotImplementedError
