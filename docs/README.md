# PettingZoo documentation

This folder contains the documentation for [PettingZoo](https://github.com/Farama-Foundation/PettingZoo).

For more information about how to contribute to the documentation go to our [CONTRIBUTING.md](https://github.com/Farama-Foundation/PettingZoo/blob/main/CONTRIBUTING.md)

## Editing an environment page

Environment documentation lives in the docstring at the top of each environment’s Python file. For example, see [/pettingzoo/classic/chess/chess.py](https://github.com/Farama-Foundation/PettingZoo/blob/main/pettingzoo/classic/chess/chess.py)

To generate the environment pages you need to execute the `docs/_scripts/gen_envs_mds.py` script:

```
cd docs
python _scripts/gen_envs_mds.py
```

## Build the Documentation

From the Shimmy repository root, install Shimmy and the documentation dependencies:

```
pip install -e .
pip install -r docs/requirements.txt
```

To build the documentation once:

```
cd docs
make dirhtml
```

To rebuild the documentation automatically every time a change is made:

```
cd docs
sphinx-autobuild -b dirhtml . _build
```

## Test the documentation
The plugin [pytest-markdown-docs](https://github.com/modal-labs/pytest-markdown-docs) allows us to test our documentation to ensure that example code runs successfully. To test, run the following command:
pytest docs --markdown-docs -m markdown-docs

## Agent and LLM support

The website is also published for LLMs and agents: `docs/_extra/llms.txt` (an index of the documentation, update it when adding or renaming pages) and `docs/_extra/robots.txt` are copied to the site root, `sphinx-sitemap` generates `sitemap.xml`, and the docs workflows build a markdown copy of every page (e.g., `api/aec/` → `api/aec.md`) with:

```
sphinx-build -b markdown -d _build/.doctrees docs _build_md
rsync -a --include='*/' --include='*.md' --exclude='*' --prune-empty-dirs _build_md/ _build/
```
