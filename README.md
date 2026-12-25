# zola_anywhere

## Brief overview

`zola_anywhere` makes a copy of a [Zola](https://www.getzola.org/) site that you can browse without a web server. Move the folder anywhere, double-click `index.html`, and follow the links.

## More info

[Brief overview](#brief-overview) · [More info](#more-info) · [Local installation](#local-installation) · [Usage](#usage) · [Tests](#tests) · [Primary dependencies](#primary-dependencies)

Zola usually links to a directory and relies on a web server to open the `index.html` inside it. When you open a page from disk, your browser may show a directory listing instead.

[make_portable.py](make_portable.py) rewrites local links in HTML and CSS relative to each file. For example, on the lighthouse page in the [sample site](sample_site/), the link to a heading on the tide pools page changes from `/walks/tide-pools/#at-low-tide` to `../tide-pools/index.html#at-low-tide`.

## Local installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) to run the script and [Zola](https://www.getzola.org/documentation/getting-started/installation/) to build the site. If you already have the project folder, open it in a terminal and skip to [Usage](#usage).

To get a fresh copy, start in the directory where you want to keep the project. Replace `REPOSITORY_URL` with the HTTPS clone URL from GitHub's **Code** menu.

```bash
mkdir zola_stuff
cd zola_stuff
git clone REPOSITORY_URL zola_anywhere
cd zola_anywhere
```

The first time you run the script, uv may download Python 3.12 and the dependency declared in the script. There's no separate environment to set up.

## Usage

Run the commands below from `zola_anywhere/`.

Point `--source-path` at the directory Zola built. It must contain `index.html`. The script reads those files and leaves them unchanged.

**Each run deletes and rebuilds the entire directory named by `--output-path`.** Use a dedicated folder for the portable copy. Neither directory can contain the other.

### Try the sample site

```bash
zola --root sample_site build --base-url / &&
uv run --python 3.12 ./make_portable.py --source-path sample_site/public --output-path sample_site/portable
```

Zola builds the sample in `sample_site/public/`. If the build succeeds, the script creates `sample_site/portable/`. Move that whole folder, open its `index.html`, and follow **The lighthouse** → **tide pools at low tide** → **Both walks**.

### Use your own site

This example assumes your site is in `../my_site/` and Zola writes its files to `public/`. Substitute your own folder names as needed.

```bash
zola --root ../my_site build --base-url / &&
uv run --python 3.12 ./make_portable.py --source-path ../my_site/public --output-path ../my_site/portable
```

Use `--base-url /` so Zola generates links without a domain for this build. The script reads local files only. It leaves full web URLs unchanged, so any images, fonts, or scripts loaded from a website still need an internet connection. It copies JavaScript files without rewriting links inside them.

Open `../my_site/portable/index.html` in your browser. If conversion fails partway through, fix the reported problem and rerun the command to replace the incomplete copy.

## Tests

From `zola_anywhere/`, run the [tests](run_tests.py) with uv.

```bash
uv run --python 3.12 ./run_tests.py
```

The tests use temporary files and Python's built-in `unittest`. They check links and assets in a moved copy, removal of obsolete files on rebuild, and protection against overlapping directories or a missing home page. They don't require Zola.

## Primary dependencies

- **lxml** (`>=6.1,<7`) is the only third-party Python package. [make_portable.py](make_portable.py) uses `lxml.html` to parse HTML and rewrite links in pages and stylesheets.
- **uv** selects Python 3.12 and installs the version of lxml specified in the script's [inline metadata](https://docs.astral.sh/uv/guides/scripts/).
- **Zola** builds the source site. The conversion script works directly on the generated files.
