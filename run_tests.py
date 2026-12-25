"""
Checks the portable site command with a temporary site.

Usage:
    uv run --python 3.12 ./run_tests.py
"""

import subprocess
import tempfile
import unittest
from pathlib import Path


def run_script(source: Path, output: Path) -> subprocess.CompletedProcess[str]:
    """
    Runs the command with its own inline dependencies.
    Called by: PortableSiteTests
    """
    script = Path(__file__).with_name('make_portable.py')
    return subprocess.run(
        ['uv', 'run', '--python', '3.12', script, '--source-path', source, '--output-path', output],
        check=False,
        capture_output=True,
        text=True,
    )


class PortableSiteTests(unittest.TestCase):
    def setUp(self) -> None:
        """
        Creates a small site outside the working directory.
        Called by: unittest.TestCase.run()
        """
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.source = Path(temporary.name) / 'public'
        self.output = Path(temporary.name) / 'portable'
        self.source.mkdir()
        (self.source / 'index.html').write_text('<a href="/notes/one/">First</a>', encoding='utf-8')

    def test_moved_site(self) -> None:
        """
        Checks navigation, headings, query strings and assets after moving the copy.
        """
        for folder in ('notes/one', 'notes/two', 'css', 'images'):
            (self.source / folder).mkdir(parents=True)
        first = Path('notes/one/index.html')
        original = """
            <link rel="stylesheet" href="/css/main.css?v=2">
            <a href="/">Home</a>
            <a href="/notes/two/?view=all#intro">Next</a>
            <a href="#here">Here</a>
            <a href="https://example.org/">Elsewhere</a>
            <img src="/images/blue%20sky.png" srcset="/images/blue%20sky.png 2x">
        """
        (self.source / first).write_text(original, encoding='utf-8')
        (self.source / 'notes/two/index.html').write_text('<h1 id="intro">Two</h1>', encoding='utf-8')
        (self.source / 'css/main.css').write_text('body { background: url(/images/blue%20sky.png) }', encoding='utf-8')
        (self.source / 'images/blue sky.png').write_bytes(b'\x89PNG\x00')

        result = run_script(self.source, self.output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.source / first).read_text(encoding='utf-8'), original)
        moved = self.output.rename(self.output.with_name('Moved site'))
        self.assertIn('href="notes/one/index.html"', (moved / 'index.html').read_text(encoding='utf-8'))
        page = (moved / first).read_text(encoding='utf-8')
        self.assertIn('href="../../index.html"', page)
        self.assertIn('href="../two/index.html?view=all#intro"', page)
        self.assertIn('href="#here"', page)
        self.assertIn('href="https://example.org/"', page)
        self.assertIn('href="../../css/main.css?v=2"', page)
        self.assertIn('src="../../images/blue%20sky.png"', page)
        self.assertIn('srcset="../../images/blue%20sky.png 2x"', page)
        self.assertIn('url(../images/blue%20sky.png)', (moved / 'css/main.css').read_text(encoding='utf-8'))
        self.assertEqual((moved / 'images/blue sky.png').read_bytes(), b'\x89PNG\x00')

    def test_overlapping_directories(self) -> None:
        """
        Checks that the command refuses to write into the source tree.
        """
        for output in (self.source, self.source / 'nested'):
            result = run_script(self.source, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('separate', result.stderr)
        self.assertFalse((self.source / 'nested').exists())

    def test_rebuild(self) -> None:
        """
        Checks that a second run updates the home page and removes obsolete files.
        """
        obsolete = self.source / 'old.css'
        obsolete.write_text('body {}', encoding='utf-8')
        result = run_script(self.source, self.output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.output / 'old.css').exists())

        obsolete.unlink()
        (self.source / 'index.html').write_text('<h1>Updated</h1>', encoding='utf-8')
        result = run_script(self.source, self.output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Updated', (self.output / 'index.html').read_text(encoding='utf-8'))
        self.assertFalse((self.output / 'old.css').exists())

    def test_missing_index(self) -> None:
        """
        Checks that an invalid source is rejected before deleting the previous copy.
        """
        self.source.joinpath('index.html').unlink()
        self.output.mkdir()
        existing = self.output / 'index.html'
        existing.write_text('Previous build', encoding='utf-8')
        result = run_script(self.source, self.output)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('index.html', result.stderr)
        self.assertEqual(existing.read_text(encoding='utf-8'), 'Previous build')


if __name__ == '__main__':
    unittest.main()
