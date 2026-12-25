"""Settings of the manual. CITATION.cff and meerkat.toml give the rest."""

extensions = [
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "autoapi.extension",
    "meerkat.sphinx_site",
]

autoapi_dirs = ["../../pychum"]
autoapi_ignore = ["*/_version.py"]
autoapi_keep_files = False
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "ase": ("https://docs.ase-lib.org/", None),
    "rgpycrumbs": ("https://rgpycrumbs.rgoswami.me", None),
    "chemparseplot": ("https://chemparseplot.rgoswami.me", None),
    "eon": ("https://eondocs.org", None),
}

html_theme_options = {"accent_color": "rose"}

meerkat_nav_links = [
    {
        "title": "PyPI",
        "url": "https://pypi.org/project/pychum/",
        "external": True,
    },
]
