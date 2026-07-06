import pathlib
import compileall

errors = []
for p in pathlib.Path('.').rglob('*.py'):
    if p.name == 'syntax_check.py':
        continue
    try:
        text = p.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        try:
            text = p.read_text(encoding='latin-1')
        except Exception:
            continue
    try:
        compile(text, str(p), 'exec')
    except SyntaxError as e:
        errors.append(f'{p}: {e.msg} on line {e.lineno}: {e.text.strip() if e.text else ""}')

if errors:
    print('errors:')
    print('\n'.join(errors))
else:
    print('ok')
