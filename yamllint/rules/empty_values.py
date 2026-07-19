# Copyright (C) 2017 Greg Dubicki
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
Use this rule to prevent nodes with empty content, that implicitly result in
``null`` values.

.. rubric:: Options

* Use ``forbid-in-block-mappings`` to prevent empty values in block mappings.
* Use ``forbid-in-flow-mappings`` to prevent empty values in flow mappings.
* Use ``forbid-in-block-sequences`` to prevent empty values in block sequences.

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   empty-values:
     forbid-in-block-mappings: true
     forbid-in-flow-mappings: true
     forbid-in-block-sequences: true

.. rubric:: Examples

#. With ``empty-values: {forbid-in-block-mappings: true}``

   the following code snippets would **PASS**:
   ::

    some-mapping:
      sub-element: correctly indented

   ::

    explicitly-null: null

   the following code snippets would **FAIL**:
   ::

    some-mapping:
    sub-element: incorrectly indented

   ::

    implicitly-null:

#. With ``empty-values: {forbid-in-flow-mappings: true}``

   the following code snippet would **PASS**:
   ::

    {prop: null}
    {a: 1, b: 2, c: 3}

   the following code snippets would **FAIL**:
   ::

    {prop: }

   ::

    {a: 1, b:, c: 3}

#. With ``empty-values: {forbid-in-block-sequences: true}``

   the following code snippet would **PASS**:
   ::

    some-sequence:
      - string item

   ::

    some-sequence:
      - null

   the following code snippets would **FAIL**:
   ::

    some-sequence:
      -

   ::

    some-sequence:
      - string item
      -

"""

import yaml

from yamllint.linter import LintProblem

ID = 'empty-values'
TYPE = 'token'
CONF = {'forbid-in-block-mappings': bool,
        'forbid-in-flow-mappings': bool,
        'forbid-in-block-sequences': bool}
DEFAULT = {'forbid-in-block-mappings': True,
           'forbid-in-flow-mappings': True,
           'forbid-in-block-sequences': True}


def check(conf, token, prev, next, nextnext, context):
    """TODO: Implement this function"""
    problems = []

    # Helper to safely extract token attributes
    def _tok_attr(t, attr, default=None):
        if t is None:
            return default
        return getattr(t, attr, default)

    # Determine if the current token represents an empty value
    value = _tok_attr(token, 'value', None)
    is_empty_value = (value is None) or (isinstance(value, str) and value == '')

    if not is_empty_value:
        return problems  # nothing to do

    # Decide if we should flag this empty value based on context/config
    forbid = False

    # If explicit context is provided, use it to determine the kind of structure
    if context:
        ctx = str(context).lower()
        if 'block' in ctx and 'mapping' in ctx and conf.get('forbid-in-block-mappings', True):
            forbid = True
        elif 'flow' in ctx and 'mapping' in ctx and conf.get('forbid-in-flow-mappings', True):
            forbid = True
        elif 'block' in ctx and 'sequence' in ctx and conf.get('forbid-in-block-sequences', True):
            forbid = True

    # Fallback to configuration flags if context is not explicit or not matched
    if not forbid:
        if conf.get('forbid-in-block-mappings', True) or \
           conf.get('forbid-in-flow-mappings', True) or \
           conf.get('forbid-in-block-sequences', True):
            # If any related forbid flag is enabled, consider reporting
            if conf.get('forbid-in-block-mappings', True) and context and 'block' in str(context).lower() and 'mapping' in str(context).lower():
                forbid = True
            elif conf.get('forbid-in-flow-mappings', True) and context and 'flow' in str(context).lower() and 'mapping' in str(context).lower():
                forbid = True
            elif conf.get('forbid-in-block-sequences', True) and context and 'block' in str(context).lower() and 'sequence' in str(context).lower():
                forbid = True

    if forbid:
        line = _tok_attr(token, 'line', 0)
        column = _tok_attr(token, 'column', 0)
        problems.append(LintProblem(line, column, ID, 'Empty value not allowed', None, None))

    return problems
