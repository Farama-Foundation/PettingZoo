# Configuration file for the Sphinx documentation builder.
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.
#
# import os
# import sys
# sys.path.insert(0, os.path.abspath('.'))

# -- Project information -----------------------------------------------------
import os
import sys

sys.path.insert(0, os.path.abspath(".."))

import pettingzoo

project = "PettingZoo"
copyright = "2023 Farama Foundation"
author = "Farama Foundation"

# The full version, including alpha/beta/rc tags
release = pettingzoo.__version__


# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    "sphinx.ext.napoleon",
    "sphinx.ext.doctest",
    "sphinx.ext.autodoc",
    "sphinx.ext.githubpages",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "myst_parser",
    "sphinx_github_changelog",
    "sphinx_copybutton",
    "sphinx_sitemap",
]

# Strip Python prompts, copying only input lines in console examples.
# Blocks without prompts are copied in full, including indentation and blank lines.
copybutton_prompt_text = r">>> |\.\.\. "
copybutton_prompt_is_regexp = True

# Add any paths that contain templates here, relative to this directory.
templates_path = ["_templates"]

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = ["README.md"]

# Napoleon settings
napoleon_use_ivar = True
napoleon_use_admonition_for_references = True
# See https://github.com/sphinx-doc/sphinx/issues/9119
napoleon_custom_sections = [("Returns", "params_style")]

# -- Options for Autodoc -------------------------------------------------

autoclass_content = "both"
autodoc_preserve_defaults = True

# -- Options for Intersphinx -----------------------------------------------

intersphinx_mapping = {
    "shimmy": ("https://shimmy.farama.org/", None),
}
intersphinx_disabled_reftypes = ["*"]


def add_agent_links(app, pagename, templatename, context, doctree):
    """Fix the canonical URL and advertise each page's markdown version.

    Sphinx builds ``pageurl`` (used for ``rel="canonical"`` and ``og:url``) as
    ``pagename + ".html"`` even with the ``dirhtml`` builder, which produces a URL
    that 404s (``api/env.html`` rather than ``api/env/``). The canonical URL always
    uses the root (latest release) site, so versioned copies point to the latest docs.
    """
    if app.builder.name != "dirhtml":
        return

    context["pageurl"] = (
        f"{app.config.html_baseurl.rstrip('/')}/{app.builder.get_target_uri(pagename)}"
    )

    # The markdown builder writes ``<pagename>.md``, see the docs workflows
    if pagename in app.env.found_docs:
        md_href = context["pathto"](f"{pagename}.md", 1)
        context["metatags"] = (
            context.get("metatags", "")
            + f'\n<link rel="alternate" type="text/markdown" href="{md_href}" />'
        )


def setup(app):
    app.connect("html-page-context", add_agent_links)


# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.
#
html_theme = "celshast"
html_title = "PettingZoo Documentation"
html_baseurl = "https://pettingzoo.farama.org"
html_copy_source = False
html_favicon = "_static/img/favicon.svg"
html_theme_options = {
    "light_logo": "img/PettingZoo.svg",
    "dark_logo": "img/PettingZoo_White.svg",
    "gtag": "G-Q4EGMJ3R24",
    "versioning": True,
    "source_repository": "https://github.com/Farama-Foundation/PettingZoo/",
    "source_branch": "main",
    "source_directory": "docs/",
}

html_static_path = ["_static"]
# Files copied verbatim to the build root (robots.txt, llms.txt)
html_extra_path = ["_extra"]

# Sitemap (sphinx-sitemap), always listing the root (latest release) URLs.
# `site_url` needs the trailing slash as sphinx-sitemap concatenates it with the page link.
site_url = html_baseurl.rstrip("/") + "/"
sitemap_url_scheme = "{link}"
sitemap_excludes = [
    "404/",
    "search/",
    "genindex/",
    "py-modindex/",
    "_modules/*",
]

# Markdown version of each page (sphinx-markdown-builder, `-b markdown`), for LLMs and agents
# Links between pages are relative, so they stay within the same docs version
markdown_uri_doc_suffix = ".md"

html_css_files = ["css/copybutton.css"]

# -- Options for MyST parser -------------------------------------------------

myst_heading_anchors = 3

# -- Generate Changelog -------------------------------------------------

sphinx_github_changelog_token = os.environ.get("SPHINX_GITHUB_CHANGELOG_TOKEN")


# -- Link check (`python docs/_scripts/linkcheck.py`) ---------------------------

linkcheck_timeout = 30
linkcheck_retries = 2
# GitHub renders line and heading anchors with JavaScript, so they can't be checked
linkcheck_anchors_ignore_for_url = [r"https://github\.com/"]
# These sites block automated requests (403 or dropped connections), though the pages exist
linkcheck_ignore = [
    r"https://www\.mastersofgames\.com/",
]
