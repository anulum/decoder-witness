# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# DECODER-WITNESS — the decoder-witness command
"""Run the ``decoder-witness`` command: one entry point, one subcommand group per capability.

The command carries the project's name, and each implemented capability adds one group.
The first group is ``round-outcomes``:

.. code-block:: text

    decoder-witness round-outcomes export OBSERVATIONS

Everything after the group name goes unchanged to the group's own entry point, here
:func:`decoder_witness.round_outcomes.main`. That entry point writes the report and
chooses the exit code.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Sequence
from typing import TextIO

from decoder_witness import round_outcomes

__all__ = ["main"]

_GROUPS: dict[str, Callable[..., int]] = {"round-outcomes": round_outcomes.main}

_USAGE = (
    "usage: decoder-witness GROUP ARGUMENTS\n"
    "groups:\n"
    "  round-outcomes  export OBSERVATIONS\n"
    "Run 'decoder-witness GROUP --help' for a group's usage.\n"
    "Exit 0 exported, 2 refused, 3 unavailable input, 4 invalid invocation.\n"
)


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Run one subcommand group and return its exit code.

    Parameters
    ----------
    argv : sequence of str or None, optional
        The group name followed by that group's arguments, for example
        ``round-outcomes export OBSERVATIONS``. Defaults to the process arguments.
        ``--help`` prints the groups.
    output : text stream or None, optional
        Report destination, defaulting to standard output. It is passed on to the group.

    Returns
    -------
    int
        The group's exit code. 4, with a JSON ``invalid_invocation`` report, when no
        known group is named. Help exits zero.

    Examples
    --------
    >>> import io
    >>> stream = io.StringIO()
    >>> main(["compare"], output=stream)
    4
    >>> stream.getvalue().splitlines()
    ['{"code": "invalid_arguments", "status": "invalid_invocation"}']
    """
    stream = sys.stdout if output is None else output
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments in (["--help"], ["-h"]):
        stream.write(_USAGE)
        return 0
    group = _GROUPS.get(arguments[0]) if arguments else None
    if group is None:
        report = {"code": "invalid_arguments", "status": "invalid_invocation"}
        stream.write(json.dumps(report, sort_keys=True, ensure_ascii=False) + "\n")
        return 4
    return group(arguments[1:], output=stream)
