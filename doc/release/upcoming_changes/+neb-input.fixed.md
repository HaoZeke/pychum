ORCA NEB input: `perpspring` accepts `cosTan` and `DNEB`, and an input without a
guess for the transition state has no line `NEB_TS_Image -1`. A second call of
`ConfigLoader.load_config` returned default settings for `idpp`, `spring` and
the other tables under `[orca.neb]`. A block added with `OrcaConfig.add_block`
can be rendered.
