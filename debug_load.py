import importlib.util
import os
root = os.path.dirname(__file__)
path = os.path.join(root, 'scheduler.py', 'scheduler.py')
print('Loading path:', path)
spec = importlib.util.spec_from_file_location('scheduler_mod', path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
print('Loaded module name:', mod.__name__)
print('Has TaskScheduler?', hasattr(mod, 'TaskScheduler'))
print('Attributes:', sorted([a for a in dir(mod) if not a.startswith('__')]))
print('\nSource head:')
with open(path, 'r', encoding='utf-8') as f:
    for i, l in enumerate(f):
        if i < 50:
            print(f'{i+1:03}:', l.rstrip())
        else:
            break
