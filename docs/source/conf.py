# Configuration file for the Sphinx documentation builder.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

project = "pychum"
copyright = "2026, Rohit Goswami"
author = "Rohit Goswami"
language = "en"
html_title = "pychum documentation"
html_logo = "../../branding/logo/pychum_logo.png"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_copybutton",
    "sphinx_design",
    "sphinx_sitemap",
    "sphinxcontrib.mermaid",
    "autoapi.extension",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "api"]

autodoc_default_options = {
    "members": True,
    "member-order": "bysource",
    "special-members": "__init__",
    "undoc-members": True,
    "exclude-members": "__weakref__",
}

autoapi_dirs = ["../../pychum"]
autoapi_ignore = ["*/_version.py"]
autoapi_keep_files = False

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "ase": ("https://wiki.fysik.dtu.dk/ase/", None),
    "rgpycrumbs": ("https://rgpycrumbs.rgoswami.me", None),
    "chemparseplot": ("https://chemparseplot.rgoswami.me", None),
    "eon": ("https://eondocs.org", None),
}

mermaid_version = "11.4.0"
mermaid_init_js = "mermaid.initialize({startOnLoad:true, theme:'neutral'});"

html_theme = "shibuya"
html_static_path = ["_static"]
html_extra_path = ["llms.txt", "llms-full.txt", "robots.txt"]
html_baseurl = "https://pychum.rgoswami.me/"

html_context = {
    "source_type": "github",
    "source_user": "HaoZeke",
    "source_repo": "pychum",
    "source_version": "main",
    "source_docs_path": "/docs/orgmode/",
}

html_sidebars = {
    "**": [
        "sidebars/localtoc.html",
        "sidebars/repo-stats.html",
        "sidebars/edit-this-page.html",
    ],
}

html_theme_options = {
    "github_url": "https://github.com/HaoZeke/pychum",
    "accent_color": "rose",
    "dark_code": True,
    "globaltoc_expand_depth": 1,
    "toctree_collapse": True,
    "toctree_maxdepth": 3,
    "toctree_titles_only": True,
    "nav_links": [
        {
            "title": "Ecosystem",
            "children": [
                {
                    "title": "rgpycrumbs",
                    "url": "https://rgpycrumbs.rgoswami.me",
                    "summary": "Core types, surfaces, and CLI dispatcher",
                    "external": True,
                },
                {
                    "title": "chemparseplot",
                    "url": "https://chemparseplot.rgoswami.me",
                    "summary": "Parsers and publication plots",
                    "external": True,
                },
                {
                    "title": "eOn",
                    "url": "https://eondocs.org",
                    "summary": "Long-timescale MD / NEB engine",
                    "external": True,
                },
                {
                    "title": "readcon-core",
                    "url": "https://github.com/lode-org/readcon-core",
                    "summary": "CON/convel I/O (Rust core; PyPI: readcon)",
                    "external": True,
                },
            ],
        },
        {
            "title": "PyPI",
            "url": "https://pypi.org/project/pychum/",
            "external": True,
        },
    ],
}

copybutton_prompt_text = r">>> |\.\.\. |\$ |In \[\d*\]: | {2,5}\.\.\.: | {5,8}: "
copybutton_prompt_is_regexp = True
copybutton_exclude = ".linenos, .gp, .go"


def _edit_source_link(filename: str) -> str | None:
    """Point Edit this page at the Org source, not the exported RST."""
    if not isinstance(filename, str):
        return None
    if filename.endswith(".rst"):
        filename = f"{filename[:-4]}.org"
    org_root = Path(__file__).resolve().parents[2] / "docs" / "orgmode"
    org_path = (org_root / filename).resolve()
    try:
        rel = org_path.relative_to(org_root)
    except ValueError:
        return None
    if not org_path.is_file():
        return None
    repo_path = f"docs/orgmode/{rel.as_posix()}"
    return f"https://github.com/HaoZeke/pychum/blob/main/{repo_path}"


def _point_edit_links_at_org(app) -> None:
    builder = getattr(app, "builder", None)
    templates = getattr(builder, "templates", None)
    if templates is None:
        return
    templates.environment.globals["edit_source_link"] = _edit_source_link


def setup(app):
    app.connect("builder-inited", _point_edit_links_at_org, priority=900)
