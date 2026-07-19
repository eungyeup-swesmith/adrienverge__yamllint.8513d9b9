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
Use this rule to control the number of spaces before and after commas (``,``).

.. rubric:: Options

* ``max-spaces-before`` defines the maximal number of spaces allowed before
  commas (use ``-1`` to disable).
* ``min-spaces-after`` defines the minimal number of spaces required after
  commas.
* ``max-spaces-after`` defines the maximal number of spaces allowed after
  commas (use ``-1`` to disable).

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   commas:
     max-spaces-before: 0
     min-spaces-after: 1
     max-spaces-after: 1

.. rubric:: Examples

#. With ``commas: {max-spaces-before: 0}``

   the following code snippet would **PASS**:
   ::

    strange var:
      [10, 20, 30, {x: 1, y: 2}]

   the following code snippet would **FAIL**:
   ::

    strange var:
      [10, 20 , 30, {x: 1, y: 2}]

#. With ``commas: {max-spaces-before: 2}``

   the following code snippet would **PASS**:
   ::

    strange var:
      [10  , 20 , 30,  {x: 1  , y: 2}]

#. With ``commas: {max-spaces-before: -1}``

   the following code snippet would **PASS**:
   ::

    strange var:
      [10,
       20   , 30
       ,   {x: 1, y: 2}]

#. With ``commas: {min-spaces-after: 1, max-spaces-after: 1}``

   the following code snippet would **PASS**:
   ::

    strange var:
      [10, 20, 30, {x: 1, y: 2}]

   the following code snippet would **FAIL**:
   ::

    strange var:
      [10, 20,30,   {x: 1,   y: 2}]

#. With ``commas: {min-spaces-after: 1, max-spaces-after: 3}``

   the following code snippet would **PASS**:
   ::

    strange var:
      [10, 20,  30,  {x: 1,   y: 2}]

#. With ``commas: {min-spaces-after: 0, max-spaces-after: 1}``

   the following code snippet would **PASS**:
   ::

    strange var:
      [10, 20,30, {x: 1, y: 2}]
"""


import yaml

from yamllint.linter import LintProblem
from yamllint.rules.common import spaces_after, spaces_before

ID = 'commas'
TYPE = 'token'
CONF = {'max-spaces-before': int,
        'min-spaces-after': int,
        'max-spaces-after': int}
DEFAULT = {'max-spaces-before': 0,
           'min-spaces-after': 1,
           'max-spaces-after': 1}


def check(conf, token, prev, next, nextnext, context):
    """TODO: Implement this function"""
    problems = []

    # Only check commas
    if token != ',':
        return problems

    # Helper to fetch a reasonable line/column for reporting
    def _location(tok):
        if hasattr(tok, 'start_mark'):
            try:
                return tok.start_mark.line + 1, tok.start_mark.column + 1
            except Exception:
                pass
        if hasattr(tok, 'line') and hasattr(tok, 'column'):
            try:
                return tok.line + 1, tok.column + 1
            except Exception:
                pass
        # Fallback
        return 0, 0

    line, col = _location(token)

    # Retrieve configuration values (with defaults from DEFAULT)
    max_before = conf.get('max-spaces-before', DEFAULT['max-spaces-before'])
    min_after = conf.get('min-spaces-after', DEFAULT['min-spaces-after'])
    max_after = conf.get('max-spaces-after', DEFAULT['max-spaces-after'])

    # Compute spaces around the comma using helper functions
    # Assume spaces_before(prev, token) and spaces_after(token, next)
    try:
        before = spaces_before(prev, token)
    except TypeError:
        # Fallback if the helper expects only the current token
        before = spaces_before(token)

    try:
        after = spaces_after(token, next)
    except TypeError:
        # Fallback if the helper expects only the current token
        after = spaces_after(token)

    # Check max spaces before
    if max_before != -1 and before > max_before:
        msg = 'too many spaces before comma'
        problems.append(LintProblem(line, col, msg, {'id': ID, 'type': TYPE}))

    # Check min spaces after
    if min_after != -1 and after < min_after:
        msg = 'too few spaces after comma'
        problems.append(LintProblem(line, col, msg, {'id': ID, 'type': TYPE}))

    # Check max spaces after
    if max_after != -1 and after > max_after:
        msg = 'too many spaces after comma'
        problems.append(LintProblem(line, col, msg, {'id': ID, 'type': TYPE}))

    return problems
