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
Use this rule to forbid trailing spaces at the end of lines.

.. rubric:: Examples

#. With ``trailing-spaces: {}``

   the following code snippet would **PASS**:
   ::

    this document doesn't contain
    any trailing
    spaces

   the following code snippet would **FAIL**:
   ::

    this document contains     """ """
    trailing spaces
    on lines 1 and 3         """ """
"""


import string

from yamllint.linter import LintProblem

ID = 'trailing-spaces'
TYPE = 'line'


def check(conf, line):
    """TODO: Implement this function"""
    # Support both (line_no, text) and plain text inputs
    if isinstance(line, tuple) and len(line) >= 2 and isinstance(line[0], int):
        line_no, text = line[0], line[1]
    else:
        line_no, text = 1, line

    # Remove potential newline characters for analysis
    content = text.rstrip('\r\n')

    # If the line ends with whitespace, report a problem
    if content.endswith(' ') or content.endswith('\t'):
        # Start column of trailing whitespace (0-based index of first trailing whitespace)
        trailing_start_0based = len(content.rstrip(' \t'))
        column = trailing_start_0based + 1  # convert to 1-based column

        return [LintProblem(line_no, column, 'error', ID, 'Trailing spaces at end of line')]

    return []
