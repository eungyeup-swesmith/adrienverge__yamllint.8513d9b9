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
Use this rule to control the number of spaces after hyphens (``-``).

.. rubric:: Options

* ``max-spaces-after`` defines the maximal number of spaces allowed after
  hyphens.

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   hyphens:
     max-spaces-after: 1

.. rubric:: Examples

#. With ``hyphens: {max-spaces-after: 1}``

   the following code snippet would **PASS**:
   ::

    - first list:
        - a
        - b
    - - 1
      - 2
      - 3

   the following code snippet would **FAIL**:
   ::

    -  first list:
         - a
         - b

   the following code snippet would **FAIL**:
   ::

    - - 1
      -  2
      - 3

#. With ``hyphens: {max-spaces-after: 3}``

   the following code snippet would **PASS**:
   ::

    -   key
    -  key2
    - key42

   the following code snippet would **FAIL**:
   ::

    -    key
    -   key2
    -  key42
"""


import yaml

from yamllint.rules.common import spaces_after

ID = 'hyphens'
TYPE = 'token'
CONF = {'max-spaces-after': int}
DEFAULT = {'max-spaces-after': 1}


def check(conf, token, prev, next, nextnext, context):
    max_spaces = int(conf.get('max-spaces-after', DEFAULT['max-spaces-after']))
    is_hyphen = False

    # Detect hyphen token
    if isinstance(token, dict):
        if token.get('value') == '-':
            is_hyphen = True
    elif isinstance(token, str):
        if token == '-':
            is_hyphen = True

    if not is_hyphen:
        return []

    # Compute spaces after the hyphen
    spaces = 0
    try:
        spaces = spaces_after(token, prev, next, nextnext, context)
    except TypeError:
        try:
            spaces = spaces_after(token, prev, next, nextnext)
        except TypeError:
            try:
                spaces = spaces_after(token, prev, next)
            except TypeError:
                try:
                    spaces = spaces_after(token)
                except Exception:
                    spaces = 0
    except Exception:
        spaces = 0

    if spaces <= max_spaces:
        return []

    # Determine position for reporting
    line = 0
    col = 0
    if isinstance(token, dict):
        line = token.get('line') or token.get('start_line') or 0
        col = token.get('column') or token.get('start_column') or 0

    message = "too many spaces after hyphen"
    error = {'line': line, 'column': col, 'message': message, 'rule': ID}

    # Try to report through context if available
    try:
        if hasattr(context, 'error'):
            context.error(line, col, message, ID)
        elif hasattr(context, 'report'):
            context.report(line, col, message, ID)
    except Exception:
        pass

    return [error]
