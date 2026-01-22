import heapq
import time
import threading
from typing import Callable, List, Tuple


class TaskScheduler:
    """A simple task scheduler that executes functions after a specified delay."""

    def __init__(self):
        self.tasks: List[Tuple[float, Callable[[], None]]] = []
        self.lock = threading.Lock()
        self.running = True

    def schedule(self, delay: float, func: Callable[[], None]) -> None:
        """Schedule a function to be executed after the given delay in seconds.

        Args:
            delay: The delay in seconds before executing the function. Must be >= 0.
            func: The function to execute.

        Raises:
            ValueError: If delay is negative.
        """
        if delay < 0:
            raise ValueError("Delay must be >= 0")

        execute_at = time.time() + delay

        with self.lock:
            heapq.heappush(self.tasks, (execute_at, func))

    def cancel_all(self) -> None:
        """Cancel all scheduled tasks."""
        with self.lock:
            self.tasks.clear()

    def run(self) -> None:
        """Run the scheduler loop, executing ready tasks in separate threads."""
        while self.running:
            now = time.time()
            with self.lock:
                while self.tasks and self.tasks[0][0] <= now:
                    _, task = heapq.heappop(self.tasks)
                    threading.Thread(target=task).start()

            time.sleep(0.01)

    def stop(self) -> None:
        """Stop the scheduler loop."""
        self.running = False
