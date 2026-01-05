import importlib, traceback
try:
    m = importlib.import_module('app')
    print('MODULE __file__:', getattr(m, '__file__', None))
    path = getattr(m, '__file__', None)
    if path:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                print('--- FILE CONTENT START ---')
                print(f.read())
                print('--- FILE CONTENT END ---')
        except Exception:
            print('Could not read module file.')
    print('MODULE DIR:', [x for x in dir(m) if not x.startswith('__')])
    print('APP ATTR:', getattr(m, 'app', None))
except Exception:
    traceback.print_exc()
