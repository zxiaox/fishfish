"""Exercise desktop controls without changing a player's settings."""
from unittest.mock import patch
import sys
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'apps/macau'))
from main import Macau, common

with tempfile.TemporaryDirectory() as folder, patch.object(common, 'config_dir', return_value=Path(folder)):
    root = tk.Tk()
    root.withdraw()
    app = Macau(root)
    for bits, expected in [('0111', '3 consecutive Tails'), ('10100', '2 consecutive Heads')]:
        app.state['rows'] = [[int(face), 10] for face in bits]
        app.refresh()
        assert str(app.streak['text']) == expected, repr(app.streak['text'])
    app.state['rows'] = [[int(face), 10] for face in '000011100']
    app.refresh()
    app.query.set('Tails')
    assert str(app.records['text']) == 'Longest streaks · Heads × 4 / Tails × 3'
    app.query.set('')
    app.state['rows'] = []
    app.add()
    assert app.state['balance'] == 2000
    app.stake.set('1')
    for n in (1, 10, 100):
        app.batch(n)
    assert len(app.table.get_children()) == 111
    app.query.set('#111')
    assert len(app.table.get_children()) == 1
    app.setting('theme', 'dark')
    for lang in common.LANGUAGES.values():
        app.setting('lang', lang)
        app.run()
        app.fields[0].current(1)
        app.mode()
        app.run()
        root.update_idletasks()
        assert app.t[28] in app.report['text']
    assert len(common.load_settings('macau')['rows']) == 111
    root.destroy()
