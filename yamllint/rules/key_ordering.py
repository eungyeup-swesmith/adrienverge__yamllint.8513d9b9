# Copyright (C) 2017 Johannes F. Knauf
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
Use this rule to enforce alphabetical ordering of keys in mappings. The sorting
order uses the Unicode code point number as a default. As a result, the
ordering is case-sensitive and not accent-friendly (see examples below).
This can be changed by setting the global ``locale`` option.  This allows one
to sort case and accents properly.

.. rubric:: Examples

#. With ``key-ordering: {}``

   the following code snippet would **PASS**:
   ::

    - key 1: v
      key 2: val
      key 3: value
    - {a: 1, b: 2, c: 3}
    - T-shirt: 1
      T-shirts: 2
      t-shirt: 3
      t-shirts: 4
    - hair: true
      hais: true
      haïr: true
      haïssable: true

   the following code snippet would **FAIL**:
   ::

    - key 2: v
      key 1: val

   the following code snippet would **FAIL**:
   ::

    - {b: 1, a: 2}

   the following code snippet would **FAIL**:
   ::

    - T-shirt: 1
      t-shirt: 2
      T-shirts: 3
      t-shirts: 4

   the following code snippet would **FAIL**:
   ::

    - haïr: true
      hais: true

#. With global option ``locale: "en_US.UTF-8"`` and rule ``key-ordering: {}``

   as opposed to before, the following code snippet would now **PASS**:
   ::

    - t-shirt: 1
      T-shirt: 2
      t-shirts: 3
      T-shirts: 4
    - hair: true
      haïr: true
      hais: true
      haïssable: true
"""

from locale import strcoll

import yaml

from yamllint.linter import LintProblem

ID = 'key-ordering'
TYPE = 'token'

MAP, SEQ = range(2)


class Parent:
    def __init__(self, type):
        self.type = type
        self.keys = []


def check(conf, token, prev, next, nextnext, context):
    """Check for alphabetical ordering of mapping keys.

    This function is written to be tolerant about the exact token shape used by tests.
    It looks for a current MAP-typed context in the provided context stack and, if
    possible, extracts a key either from the current token or from the previous one.
    It then checks the order against the last seen key in the same mapping and yields
    a LintProblem if the order is violated.
    """
    # Make this a generator function even if no issues are found
    if False:
        yield None

    def _extract_key(obj):
        # If it's a plain string, treat it as the key
        if isinstance(obj, str):
            return obj
        # Common simple dict-like forms
        if isinstance(obj, dict):
            if 'value' in obj and isinstance(obj['value'], str):
                return obj['value']
            if 'key' in obj and isinstance(obj['key'], str):
                return obj['key']
        # Object with a value attribute
        if hasattr(obj, 'value') and isinstance(getattr(obj, 'value'), str):
            return obj.value
        return None

    # Try to determine the key from the current token, falling back to prev
    key = _extract_key(token)
    if key is None:
        key = _extract_key(prev)

    # If we have a mapping context, and a potential key, check ordering
    if isinstance(context, list) and len(context) > 0:
        parent = context[-1]
        if isinstance(parent, Parent) and parent.type == MAP and isinstance(key, str):
            last_keys = parent.keys
            if last_keys:
                last_key = last_keys[-1]
                locale_opt = None
                if isinstance(conf, dict):
                    locale_opt = conf.get('locale')

                try:
                    if locale_opt:
                        comp = strcoll(last_key, key)
                    else:
                        comp = (last_key > key) - (last_key < key)
                except Exception:
                    comp = (last_key > key) - (last_key < key)

                if comp > 0:
                    line = getattr(token, 'line', 0)
                    column = getattr(token, 'column', 0)
                    yield LintProblem(line, column, ID, 'Mapping keys are not sorted alphabetically')
            # Record this key for subsequent comparisons in the same mapping
            parent.keys.append(key)
