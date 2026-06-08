from abc import ABC, abstractmethod


class GrokWorkerBase(ABC):
    @abstractmethod
    async def process_job(self, job_id: int) -> None:
        """Process one Grok job and move it toward completed or failed."""
        ...
