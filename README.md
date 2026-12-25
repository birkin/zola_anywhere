# zola_anywhere

[Brief overview](#brief-overview) · [More info](#more-info) · [Local installation](#local-installation) · [Usage](#usage) · [Tests](#tests) · [Primary dependencies](#primary-dependencies)

--- 

## Brief overview

`zola_anywhere` makes a copy of a built [Zola](https://www.getzola.org/) site that you can browse without a web server. Move the folder anywhere, double-click `index.html`, and follow the links.


## More info

Zola's build process requires specification of a base URL and assumes a web server will serve the generated HTML pages

[make_portable.py](make_portable.py) makes a copy of the built Zola site, and in that copy, rewrites internal links in HTML and CSS so that the resulting site can be:
- browsed locally by opening the root `index.html` file in a web-browser (via the "Open File..." menu).
- placed, without modification, at any desired subdirectory on a web-server and work.  


## Local installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) to run the script and [Zola](https://www.getzola.org/documentation/getting-started/installation/) to build the site. If you already have the project folder, open it in a terminal and skip to [Usage](#usage).

Confirm you're able to run:
`uv --version` and `zola --version` without errors.

To get a fresh copy, start in the directory where you want to keep the project.

```bash
mkdir zola_stuff
cd zola_stuff
git clone https://github.com/birkin/zola_anywhere.git
cd zola_anywhere
```

The first time you run the script, uv may download Python 3.12.16 and the dependency declared in the script. There's no separate environment to set up.


## Usage

Run the commands below from `zola_anywhere/`.

Point `--source-path` at the directory Zola built. It must contain `index.html`. The script reads those files and leaves them unchanged.

**Each run deletes and rebuilds the entire directory named by `--output-path`.** Use a dedicated folder for the portable copy. Neither directory can contain the other.

### Try the sample site

The `../` paths put both generated folders in `zola_stuff/`, outside the `zola_anywhere/` Git repository.

```bash
zola --root "./sample_site" build --base-url "/" --output-dir "../sample_public" --force &&
uv run --python "3.12.16" ./make_portable.py --source-path "../sample_public" --output-path "../sample_portable"
```

With `--force`, Zola replaces `../sample_public/` on each build. If the build succeeds, the script reads that folder and rebuilds `../sample_portable/`.

Open `../sample_portable/index.html` and follow **The lighthouse** → **tide pools at low tide** → **Both walks**. You can move the entire `sample_portable/` folder and try the same links again.

### Use your own site

This example assumes your site is in `../my_site/` and Zola writes its files to `public/`. Substitute your own folder names as needed.

```bash
zola --root "../my_site" build --base-url "/" &&
uv run --python "3.12.16" ./make_portable.py --source-path "../my_site/public" --output-path "../my_site/portable"
```

Use `--base-url "/"` so Zola generates links without a domain for this build. The script reads local files only. It leaves full web URLs unchanged, so any images, fonts, or scripts loaded from a website still need an internet connection. It copies JavaScript files without rewriting links inside them.

Open `../my_site/portable/index.html` in your browser. If conversion fails partway through, fix the reported problem and rerun the command to replace the incomplete copy.


## Tests

From `zola_anywhere/`, run the [tests](run_tests.py) with uv.

```bash
uv run --python 3.12.16 ./run_tests.py
```

The tests use temporary files and Python's built-in `unittest`. They check links and assets in a moved copy, removal of obsolete files on rebuild, and protection against overlapping directories or a missing home page. They don't require Zola.


## Primary dependencies

- **lxml** is the only third-party Python package. [make_portable.py](make_portable.py) uses `lxml.html` to parse HTML and rewrite links in pages and stylesheets.
- **uv** uses the version of python and lxml specified in the script's [inline metadata](https://docs.astral.sh/uv/guides/scripts/).
- **Zola** builds the source site. The conversion script works directly on the generated files.

---
