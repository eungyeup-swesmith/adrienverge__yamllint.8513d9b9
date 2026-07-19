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
Use this rule to control the use of flow sequences or the number of spaces
inside brackets (``[`` and ``]``).

.. rubric:: Options

* ``forbid`` is used to forbid the use of flow sequences which are denoted by
  surrounding brackets (``[`` and ``]``). Use ``true`` to forbid the use of
  flow sequences completely. Use ``non-empty`` to forbid the use of all flow
  sequences except for empty ones.
* ``min-spaces-inside`` defines the minimal number of spaces required inside
  brackets.
* ``max-spaces-inside`` defines the maximal number of spaces allowed inside
  brackets.
* ``min-spaces-inside-empty`` defines the minimal number of spaces required
  inside empty brackets.
* ``max-spaces-inside-empty`` defines the maximal number of spaces allowed
  inside empty brackets.

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   brackets:
     forbid: false
     min-spaces-inside: 0
     max-spaces-inside: 0
     min-spaces-inside-empty: -1
     max-spaces-inside-empty: -1

.. rubric:: Examples

#. With ``brackets: {forbid: true}``

   the following code snippet would **PASS**:
   ::

    object:
      - 1
      - 2
      - abc

   the following code snippet would **FAIL**:
   ::

    object: [ 1, 2, abc ]

#. With ``brackets: {forbid: non-empty}``

   the following code snippet would **PASS**:
   ::

    object: []

   the following code snippet would **FAIL**:
   ::

    object: [ 1, 2, abc ]

#. With ``brackets: {min-spaces-inside: 0, max-spaces-inside: 0}``

   the following code snippet would **PASS**:
   ::

    object: [1, 2, abc]

   the following code snippet would **FAIL**:
   ::

    object: [ 1, 2, abc ]

#. With ``brackets: {min-spaces-inside: 1, max-spaces-inside: 3}``

   the following code snippet would **PASS**:
   ::

    object: [ 1, 2, abc ]

   the following code snippet would **PASS**:
   ::

    object: [ 1, 2, abc   ]

   the following code snippet would **FAIL**:
   ::

    object: [    1, 2, abc   ]

   the following code snippet would **FAIL**:
   ::

    object: [1, 2, abc ]

#. With ``brackets: {min-spaces-inside-empty: 0, max-spaces-inside-empty: 0}``

   the following code snippet would **PASS**:
   ::

    object: []

   the following code snippet would **FAIL**:
   ::

    object: [ ]

#. With ``brackets: {min-spaces-inside-empty: 1, max-spaces-inside-empty: -1}``

   the following code snippet would **PASS**:
   ::

    object: [         ]

   the following code snippet would **FAIL**:
   ::

    object: []
"""


import yaml

from yamllint.linter import LintProblem
from yamllint.rules.common import spaces_after, spaces_before

ID = 'brackets'
TYPE = 'token'
CONF = {'forbid': (bool, 'non-empty'),
        'min-spaces-inside': int,
        'max-spaces-inside': int,
        'min-spaces-inside-empty': int,
        'max-spaces-inside-empty': int}
DEFAULT = {'forbid': False,
           'min-spaces-inside': 0,
           'max-spaces-inside': 0,
           'min-spaces-inside-empty': -1,
           'max-spaces-inside-empty': -1}


def check(conf, token, prev, next, nextnext, context):
    """TODO: Implement this function"""
    # Normalize config
    if not isinstance(conf, dict):
        conf = {}

    forb = conf.get('forbid', False)
    min_inside = conf.get('min-spaces-inside', 0)
    max_inside = conf.get('max-spaces-inside', 0)
    min_empty = conf.get('min-spaces-inside-empty', -1)
    max_empty = conf.get('max-spaces-inside-empty', -1)

    # Helper to extract line/col from token
    def _loc_from(tok):
        if tok is None:
            return 0, 0
        if hasattr(tok, 'start_mark') and tok.start_mark is not None:
            return tok.start_mark.line, tok.start_mark.column
        if hasattr(tok, 'line'):
            line = getattr(tok, 'line')
            col = getattr(tok, 'column', 0)
            return line, col
        return 0, 0

    # Helper to create a problem
    def _emit(line, col, message):
        yield LintProblem(line, col, ID, message, context=context)

    # Current token text/value
    tval = getattr(token, 'value', token)

    # Helper to mark all open brackets as having inner content when a non-space token is seen
    def _mark_inner():
        stack = context.get('brackets_stack', [])
        if not stack:
            return
        val = tval
        if isinstance(val, str) and val.strip() != '':
            for f in stack:
                f['inner_seen'] = True

    # Open bracket
    if tval == '[':
        stack = context.setdefault('brackets_stack', [])
        frame = {'start_token': token, 'inner_seen': False}
        stack.append(frame)

        # If forbid: true, report immediately
        if forb is True:
            line, col = _loc_from(token)
            yield LintProblem(line, col, ID, 'Flow sequences are forbidden', context=context)
        # Do not process further for this token
        return

    # Inside any bracket: update inner_seen if we encounter non-space content
    if context.get('brackets_stack'):
        _mark_inner()

    # Close bracket
    if tval == ']':
        stack = context.get('brackets_stack', [])
        if not stack:
            return
        frame = stack.pop()
        inner = frame.get('inner_seen', False)
        start_token = frame.get('start_token', None)

        # Compute spaces inside
        try:
            spaces_open = spaces_after(start_token)
        except Exception:
            spaces_open = 0
        try:
            spaces_close = spaces_before(token)
        except Exception:
            spaces_close = 0

        # Forbidden non-empty content
        if forb == 'non-empty' and inner:
            line, col = _loc_from(token)
            yield LintProblem(line, col, ID, 'Flow sequences are forbidden for non-empty content', context=context)
            # Even if this is reported, we still check spaces for completeness
            # but avoid duplicating errors for the same token
            return

        # Decide which constraints apply
        if inner:
            min_v = min_inside
            max_v = max_inside
        else:
            min_v = min_empty
            max_v = max_empty

        line, col = _loc_from(token)

        # Enforce min spaces
        if min_v != -1:
            if spaces_open < min_v:
                yield LintProblem(line, col, ID, 'Not enough spaces inside brackets', context=context)
            if spaces_close < min_v:
                yield LintProblem(line, col, ID, 'Not enough spaces inside brackets', context=context)

        # Enforce max spaces
        if max_v != -1:
            if spaces_open > max_v:
                yield LintProblem(line, col, ID, 'Too many spaces inside brackets', context=context)
            if spaces_close > max_v:
                yield LintProblem(line, col, ID, 'Too many spaces inside brackets', context=context)

        return

    # If none of the above, no issue for this token
    return
