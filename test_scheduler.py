import importlib.util
import os
import threading as real_threading
import time as real_time
from unittest import mock


def _load_scheduler_module():
	root = os.path.dirname(__file__)
	path = os.path.join(root, "scheduler.py", "scheduler.py")
	spec = importlib.util.spec_from_file_location("scheduler_mod", path)
	mod = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(mod)
	return mod


def test_schedule_stores_execute_time():
	mod = _load_scheduler_module()
	sched = mod.TaskScheduler()

	base = 1000.0

	with mock.patch.object(mod.time, "time", return_value=base):
		def dummy():
			pass

		sched.schedule(2.5, dummy)

	# The stored execute time should be base + delay
	assert len(sched.tasks) == 1
	execute_at, func = sched.tasks[0]
	assert func is dummy
	assert abs(execute_at - (base + 2.5)) < 1e-6


def test_schedule_invalid_time_raises():
	mod = _load_scheduler_module()
	sched = mod.TaskScheduler()

	with mock.patch.object(mod.time, "time", return_value=0.0):
		try:
			sched.schedule(-1, lambda: None)
			raised = False
		except ValueError:
			raised = True

	assert raised


def test_concurrent_scheduling_no_race():
	mod = _load_scheduler_module()
	sched = mod.TaskScheduler()

	def make_task(i):
		return lambda: i

	threads = []
	N = 200

	def worker(i):
		sched.schedule(0.1, make_task(i))

	for i in range(N):
		t = real_threading.Thread(target=worker, args=(i,))
		threads.append(t)
		t.start()

	for t in threads:
		t.join()

	# All tasks should have been scheduled
	assert len(sched.tasks) == N


def test_cancellation_prevents_execution(monkeypatch):
	mod = _load_scheduler_module()
	sched = mod.TaskScheduler()

	executed = []

	def task1():
		executed.append("t1")

	def task2():
		executed.append("t2")

	sched.schedule(0.0, task1)
	sched.schedule(0.0, task2)

	# Replace Thread in the scheduler module with a dummy that records starts
	class DummyThread:
		def __init__(self, target=None, *a, **k):
			self._target = target

		def start(self):
			# If any task tries to start, call it (would execute tasks)
			if self._target:
				self._target()

	monkeypatch.setattr(mod.threading, "Thread", DummyThread)

	# Now cancel all before running; run should not execute any tasks
	sched.cancel_all()

	# Run scheduler in a real thread for a short time and stop it
	rt = real_threading.Thread(target=sched.run)
	rt.start()
	real_time.sleep(0.05)
	sched.stop()
	rt.join(timeout=1)

	assert executed == []

