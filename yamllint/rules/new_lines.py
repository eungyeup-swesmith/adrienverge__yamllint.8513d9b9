# Copyright (C) 2016 Adrien Vergé
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""
Use this rule to force the type of new line characters.

.. rubric:: Options

* Set ``type`` to ``unix`` to enforce UNIX-typed new line characters (``\\n``),
  set ``type`` to ``dos`` to enforce DOS-typed new line characters
  (``\\r\\n``), or set ``type`` to ``platform`` to infer the type from the
  system running yamllint (``\\n`` on POSIX / UNIX / Linux / Mac OS systems or
  ``\\r\\n`` on DOS / Windows systems).

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   new-lines:
     type: unix
"""

from os import linesep

from yamllint.linter import LintProblem

ID = 'new-lines'
TYPE = 'line'
CONF = {'type': ('unix', 'dos', 'platform')}
DEFAULT = {'type': 'unix'}


def check(conf, line):
    """TODO: Implement this function"""
    # Determine desired newline type
    typ = conf.get('type', DEFAULT['type'])
    if typ == 'platform':
        desired_nl = linesep
    elif typ == 'unix':
        desired_nl = '\n'
    elif typ == 'dos':
        desired_nl = '\r\n'
    else:
        desired_nl = linesep  # fallback

    # Try to extract the textual content that may include the trailing newline
    text = None
    if isinstance(line, dict):
        for key in ('value', 'line', 'content'):
            if key in line:
                text = line[key]
                break
        if text is None and 'line' in line:
            text = line['line']
    elif isinstance(line, str):
        text = line
    else:
        # Attempt to read common attributes
        for attr in ('value', 'line', 'content'):
            if hasattr(line, attr):
                text = getattr(line, attr)
                break

    actual_nl = None
    if isinstance(text, str):
        if text.endswith('\r\n'):
            actual_nl = '\r\n'
        elif text.endswith('\n'):
            actual_nl = '\n'
        elif text.endswith('\r'):
            actual_nl = '\r'

    # If we can't determine the actual newline, don't flag
    if actual_nl is None:
        return []

    if actual_nl != desired_nl:
        # Determine a line number if available
        line_no = None
        if isinstance(line, dict):
            line_no = line.get('line_number') or line.get('lineno')
        else:
            line_no = getattr(line, 'line_number', None)

        if line_no is None:
            line_no = 0

        message = "New line characters should be %s (platform: %s)" % (typ, repr(desired_nl))
        # Construct a LintProblem. The exact signature is typically (line, column, level, message, rule)
        lp = LintProblem(line_no, None, 'error', message, ID)
        return [lp]

    return []
