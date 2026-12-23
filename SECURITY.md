# Security Policy

## Reporting a vulnerability

Email the maintainer at [rgoswami@ieee.org](mailto:rgoswami@ieee.org) with a
description, a reproducer, the affected version, and the expected impact. Do
not open a public issue for security matters.

There is no bug bounty.

## Supported versions

Security fixes land on `main` and ship in the next release. Older releases
receive best-effort attention; upgrade to the latest one.

## Scope

In scope: the TOML loader, and the renderers that write ORCA, NWChem and eOn
inputs from it.

Out of scope: ORCA, NWChem and eOn themselves, and the text that a user puts
into `kwlines` or `extra_blocks`, which goes to the ORCA input as it is.
