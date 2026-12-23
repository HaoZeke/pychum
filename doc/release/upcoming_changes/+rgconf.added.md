The extra `pychum[rgconf]` checks eOn options.
`EonConfigRenderer.resolve_with_rgconf` resolves the rendered `config.ini` and
raises for an unknown key or an illegal value. `validate_with_rgconf` does the
same where `rgconf` is installed, and returns `None` elsewhere.
