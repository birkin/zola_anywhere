# /// script
# requires-python = ">=3.12.16,<3.13"
# dependencies = ["lxml~=6.2.0"]
# ///

"""
Makes a separate copy of a Zola site that opens directly from disk.

Usage:
    zola --root sample_site build --base-url /
    uv run --python 3.12 ./make_portable.py --source-path sample_site/public --output-path sample_site/portable

Each run deletes and rebuilds the output directory. Keep only generated
files there. Move the whole folder anywhere and open its index.html.

Build with --base-url / so internal URLs start with a slash. The script
leaves full web URLs alone and does not download external resources.
"""

import argparse
import posixpath
import re
import shutil
from functools import partial
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from lxml import html


def portable_url(url: str, source: Path, directory: str) -> str:
    """
    Points a local URL at the actual file, relative to the page or stylesheet.
    Called by: rewrite_file()
    """
    parts = urlsplit(url)
    result = url
    if parts.path and not parts.scheme and not url.startswith('//'):
        ## Resolve against the site root, even for links containing ../.
        path = posixpath.join('/', directory, unquote(parts.path))
        target = posixpath.normpath(path).lstrip('/')
        if (source / target / 'index.html').is_file():
            target = posixpath.join(target, 'index.html')
        if (source / target).is_file():
            relative = posixpath.relpath(target, directory)
            result = parts._replace(path=quote(relative, safe='/@+')).geturl()
    return result


def rewrite_file(source: Path, relative_path: Path) -> str:
    """
    Rewrites links in HTML and CSS using the file's location in the site.
    Called by: make_portable()
    """
    content = (source / relative_path).read_text(encoding='utf-8')
    rewrite = partial(portable_url, source=source, directory=relative_path.parent.as_posix())

    if relative_path.suffix.lower() == '.css':
        ## Use the same CSS link handling as an embedded style sheet.
        style = html.Element('style')
        style.text = content
        style.rewrite_links(rewrite)
        result = style.text or ''
    else:
        document = html.document_fromstring(content)
        document.rewrite_links(rewrite)
        ## lxml handles src, but not the image candidates in srcset.
        for element in document.iter('img', 'source'):
            if srcset := element.get('srcset'):
                tokens = re.split(r'(,\s*|\s+)', srcset)
                for index, token in enumerate(tokens):
                    if token.startswith('/'):
                        tokens[index] = rewrite(token)
                element.set('srcset', ''.join(tokens))
        result = html.tostring(document, encoding='unicode', doctype='<!doctype html>')
    if isinstance(result, bytes):
        result = result.decode('utf-8')
    return result


def make_portable(source_path: Path, output_path: Path) -> None:
    """
    Rebuilds the output directory from scratch and leaves the source intact.
    Called by: main()
    """
    source = source_path.resolve()
    output = output_path.resolve()
    if not (source / 'index.html').is_file():
        raise ValueError('The source must be a built site containing index.html.')
    if output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError('Choose separate source and output directories. Neither can contain the other.')
    if Path.cwd().is_relative_to(output) or Path(__file__).resolve().is_relative_to(output):
        raise ValueError('The output directory cannot contain the working directory or this script.')

    if output_path.exists():
        shutil.rmtree(output_path)

    for path in source.rglob('*'):
        if path.is_symlink():
            raise ValueError(f'Cannot copy a symbolic link: {path.relative_to(source)}')
        if not path.is_file():
            continue
        relative_path = path.relative_to(source)
        destination = output / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() in {'.html', '.htm', '.css'}:
            destination.write_text(rewrite_file(source, relative_path), encoding='utf-8')
        else:
            shutil.copyfile(path, destination)


def main() -> None:
    """
    Reads the two directory paths and creates the portable site.
    Called by: the script entry point
    """
    parser = argparse.ArgumentParser(description='Makes a copy of a Zola site for browsing from disk.')
    parser.add_argument('--source-path', type=Path, required=True, help='Site built with zola build --base-url /')
    parser.add_argument('--output-path', type=Path, required=True, help='Directory to delete and rebuild on every run')
    args = parser.parse_args()
    try:
        make_portable(args.source_path, args.output_path)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f'Open {args.output_path / "index.html"} in a browser.')


if __name__ == '__main__':
    main()
