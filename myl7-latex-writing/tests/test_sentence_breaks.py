import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'split_sentences.py'


class SentenceBreaks(unittest.TestCase):
    def check_passage(self, source, expected):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'paper.tex'
            path.write_text(source, encoding='utf-8')
            command = [sys.executable, str(SCRIPT)]
            subprocess.run(command + [str(path)], check=True, capture_output=True)
            self.assertEqual(path.read_text(encoding='utf-8'), expected)
            if source != expected:
                subprocess.run(command + ['--verify-against', str(path) + '.bak', str(path)],
                               check=True, capture_output=True)
            self.assertEqual(subprocess.check_output(command + ['--diff', str(path)]), b'')

    def test_sentence_starters(self):
        for starter in ['iOS devices passed.', 'macOS passed.', 'pytest passed.',
                        '42 trials passed.', 'Überall war es still.', '“All done.”']:
            with self.subTest(starter=starter):
                self.check_passage('The first trial failed. ' + starter,
                                   'The first trial failed.\n' + starter)

    def test_protected_content_and_abbreviations(self):
        for source, expected in [
            (r'See Fig. 2 and Eq. 3. iOS passed.',
             'See Fig. 2 and Eq. 3.\niOS passed.'),
            (r'We follow Smith et al. and use 0.82.', r'We follow Smith et al. and use 0.82.'),
            (r'We set $x=1$. Does it work? yes!', 'We set $x=1$.\nDoes it work?\nyes!'),
            (r'See \cite{key}. pytest passed. % Why? Keep this.',
             'See \\cite{key}.\npytest passed. % Why? Keep this.'),
            (r'Use \verb|Inside. Keep.| here. Next.', 'Use \\verb|Inside. Keep.| here.\nNext.'),
        ]:
            with self.subTest(source=source):
                self.check_passage(source, expected)


if __name__ == '__main__':
    unittest.main()
