import time
import threading


class TaskScheduler:
    def __init__(self):
        self.tasks = []
        self.lock = threading.Lock()
        self.running = True

    def schedule(self, delay, func):
        if delay < 0:
            raise ValueError("Delay must be >= 0")

        execute_at = time.time() + delay

        with self.lock:
            self.tasks.append((execute_at, func))

    def cancel_all(self):
        with self.lock:
            self.tasks.clear()

    def run(self):
        while self.running:
            now = time.time()
            with self.lock:
                ready = [t for t in self.tasks if t[0] <= now]
                self.tasks = [t for t in self.tasks if t[0] > now]

            for _, task in ready:
                threading.Thread(target=task).start()

            time.sleep(0.01)

    def stop(self):
        self.running = False
