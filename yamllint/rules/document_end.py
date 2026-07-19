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
Use this rule to require or forbid the use of document end marker (``...``).

.. rubric:: Options

* Set ``present`` to ``true`` when the document end marker is required, or to
  ``false`` when it is forbidden.

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   document-end:
     present: true

.. rubric:: Examples

#. With ``document-end: {present: true}``

   the following code snippet would **PASS**:
   ::

    ---
    this:
      is: [a, document]
    ...
    ---
    - this
    - is: another one
    ...

   the following code snippet would **FAIL**:
   ::

    ---
    this:
      is: [a, document]
    ---
    - this
    - is: another one
    ...

#. With ``document-end: {present: false}``

   the following code snippet would **PASS**:
   ::

    ---
    this:
      is: [a, document]
    ---
    - this
    - is: another one

   the following code snippet would **FAIL**:
   ::

    ---
    this:
      is: [a, document]
    ...
    ---
    - this
    - is: another one
"""


import yaml

from yamllint.linter import LintProblem

ID = 'document-end'
TYPE = 'token'
CONF = {'present': bool}
DEFAULT = {'present': True}


def check(conf, token, prev, next, nextnext, context):
    """Implement document-end rule check."""
    present = bool(conf.get('present', True))

    if context is None:
        context = {}

    # Initialize context state
    if 'in_document' not in context:
        context['in_document'] = False
    if 'document_end_seen' not in context:
        context['document_end_seen'] = False

    def _get_pos(tok):
        if tok is None:
            return (1, 0)
        # Try common PyYAML token position attributes
        line = getattr(tok, 'line', None)
        column = getattr(tok, 'column', None)
        if line is not None and column is not None:
            return (line, column)
        # Some tokens may have start_mark with line/column
        start_mark = getattr(tok, 'start_mark', None)
        if start_mark is not None:
            l = getattr(start_mark, 'line', None)
            c = getattr(start_mark, 'column', None)
            if l is not None and c is not None:
                return (l, c)
        return (1, 0)

    def is_doc_start(tok):
        tt = getattr(tok, 'type', None)
        val = getattr(tok, 'value', None)
        if tt is not None and str(tt).upper() in ('DOCUMENT_START', 'DOCUMENT-START'):
            return True
        if val == '---':
            return True
        return False

    def is_doc_end(tok):
        tt = getattr(tok, 'type', None)
        val = getattr(tok, 'value', None)
        if tt is not None and str(tt).upper() in ('DOCUMENT_END', 'DOCUMENT-END'):
            return True
        if val == '...':
            return True
        return False

    # If we encounter a document end marker
    if is_doc_end(token):
        if not present:
            line, col = _get_pos(token)
            return LintProblem(line, col, ID, 'Document end marker is forbidden')
        context['document_end_seen'] = True
        return None

    # If we encounter a new document start
    if is_doc_start(token):
        # If we already started a document and haven't seen an end marker, it's a violation
        if context['in_document'] and not context['document_end_seen']:
            if present:
                line, col = _get_pos(token)
                return LintProblem(line, col, ID, 'Document end marker is missing')
        # Start a new document
        context['in_document'] = True
        context['document_end_seen'] = False
        return None

    return None
