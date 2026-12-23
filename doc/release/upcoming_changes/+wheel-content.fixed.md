The wheel and the source archive hold the Jinja templates. Without them
`render_orca` and `render_nwchem` raised `TemplateNotFound` in every
installation of 1.4.0 to 1.5.0. The wheel no longer puts `tests/` and
`_version.py` at the top level of `site-packages`.
