Configuration values are checked before they are written. A wrong type raises
`TypeError`, for example `nimgs = "5"`. `ValueError` is raised for a number that
is not finite, a line break in a name, an atom label that is not an element, a
scan with the wrong number of atoms, and a missing `[orca]` table.
