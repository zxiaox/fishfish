import importlib.util
import itertools
import json
import unittest
from pathlib import Path

from shared.common import LANGUAGES, VERSIONS, REPO, find_latest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('macau_game', ROOT / 'apps/macau/game.py')
game = importlib.util.module_from_spec(spec)
spec.loader.exec_module(game)


class MacauTests(unittest.TestCase):
    def test_version_and_languages(self):
        tag = 'macau-v' + VERSIONS['macau']
        release = dict(tag_name=tag, html_url=f'https://github.com/{REPO}/releases/tag/{tag}')
        self.assertTrue(find_latest([release], 'macau', '0.2.1'))
        self.assertIsNone(find_latest([release], 'macau'))
        source = (ROOT / 'shared/locales/macau/messages.js').read_text(encoding='utf-8')
        messages = json.loads(source.split('=', 1)[1])
        self.assertEqual(set(messages), set(LANGUAGES.values()))
        for labels in messages.values():
            self.assertEqual(len(labels), 46)
            self.assertTrue(all(labels))

    def test_streak_stats(self):
        for bits, current, longest in [
            ('', 0, [0, 0]), ('111', 3, [0, 3]), ('1110', 1, [1, 3]),
            ('0111', 3, [1, 3]), ('10100', 2, [2, 1]), ('000011100', 2, [4, 3])
        ]:
            rows = [[int(face), i] for i, face in enumerate(bits)]
            self.assertEqual(game.streak_stats(rows), (current, longest))

    def test_batches(self):
        state = dict(balance=25, rows=[])
        self.assertEqual(game.play(state, 100, 10, 0, lambda _: 1), (2, 100, -20))
        for count in (1, 10, 100):
            self.assertEqual(game.play(state, count, 1, 1, lambda _: 1), (count, count, count))
        self.assertEqual(state['balance'], 116)
        self.assertEqual(len(state['rows']), 113)

    def test_streaks(self):
        for r in range(1, 9):
            samples = [''.join(s) for s in itertools.product('01', repeat=r)]
            for n in range(1, r+2):
                for either in (True, False):
                    hits = sum('0'*n in s or (either and '1'*n in s) for s in samples)
                    self.assertEqual(game.probability(r, n, either), hits/len(samples))
