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
Use this rule to control the position and formatting of comments.

.. rubric:: Options

* Use ``require-starting-space`` to require a space character right after the
  ``#``. Set to ``true`` to enable, ``false`` to disable.
* Use ``ignore-shebangs`` to ignore a
  `shebang <https://en.wikipedia.org/wiki/Shebang_(Unix)>`_ at the beginning of
  the file when ``require-starting-space`` is set.
* ``min-spaces-from-content`` is used to visually separate inline comments from
  content. It defines the minimal required number of spaces between a comment
  and its preceding content.

.. rubric:: Default values (when enabled)

.. code-block:: yaml

 rules:
   comments:
     require-starting-space: true
     ignore-shebangs: true
     min-spaces-from-content: 2

.. rubric:: Examples

#. With ``comments: {require-starting-space: true}``

   the following code snippet would **PASS**:
   ::

    # This sentence
    # is a block comment

   the following code snippet would **PASS**:
   ::

    ##############################
    ## This is some documentation

   the following code snippet would **FAIL**:
   ::

    #This sentence
    #is a block comment

#. With ``comments: {min-spaces-from-content: 2}``

   the following code snippet would **PASS**:
   ::

    x = 2 ^ 127 - 1  # Mersenne prime number

   the following code snippet would **FAIL**:
   ::

    x = 2 ^ 127 - 1 # Mersenne prime number
"""


from yamllint.linter import LintProblem

ID = 'comments'
TYPE = 'comment'
CONF = {'require-starting-space': bool,
        'ignore-shebangs': bool,
        'min-spaces-from-content': int}
DEFAULT = {'require-starting-space': True,
           'ignore-shebangs': True,
           'min-spaces-from-content': 2}


def check(conf, comment):
    """TODO: Implement this function"""
    problems = []

    # Helpers to create a LintProblem instance in a robust way (try multiple signatures)
    def _make_problem(lineno, colno, message):
        args_variants = [
            (lineno, colno, message, ID),
            (lineno, colno, message),
            (lineno, message, ID),
            (lineno, message),
            (lineno, colno, message, ID, 'error'),
        ]
        for args in args_variants:
            try:
                return LintProblem(*args)
            except TypeError:
                continue
        return None

    # Extract text, line, and column information from the comment object
    if isinstance(comment, str):
        text = comment
        line_no = 1
        col_no = 1
    else:
        text = getattr(comment, 'value', None)
        if text is None:
            # fall back to common attribute names
            text = getattr(comment, 'line', None)
        if text is None:
            text = str(comment)

        line_no = getattr(comment, 'line', None)
        if line_no is None:
            line_no = getattr(comment, 'start_line', 1)
        col_no = getattr(comment, 'column', None)
        if col_no is None:
            col_no = getattr(comment, 'start_column', 1)
        if line_no is None:
            line_no = 1
        if col_no is None:
            col_no = 1

    line_no = int(line_no)
    col_no = int(col_no)

    # Basic config defaults
    require_space = conf.get('require-starting-space', DEFAULT['require-starting-space'])
    ignore_shebangs = conf.get('ignore-shebangs', DEFAULT['ignore-shebangs'])
    min_spaces = conf.get('min-spaces-from-content', DEFAULT['min-spaces-from-content'])

    if not text:
        return problems

    # If first line and it's a shebang and we ignore shebangs, skip checks for this line
    if line_no == 1 and ignore_shebangs and text.lstrip().startswith('#!'):
        return problems

    stripped = text.lstrip()

    # Only enforce on lines that start with '#'
    if not stripped.startswith('#'):
        return problems

    # If line starts with at least two '#', treat as a header/documentation line and pass
    if stripped.startswith('##'):
        return problems

    # Enforce starting space after the first '#'
    if require_space:
        # If line is a solitary '#' or '# ' or '#<space>' is present, it's fine.
        if len(stripped) >= 2 and stripped[1] != ' ':
            msg = "Comments should start with '# '"
            p = _make_problem(line_no, 1, msg)
            if p:
                problems.append(p)

    # Enforce minimum spaces before an inline comment
    hash_idx = text.find('#')
    if hash_idx > 0:
        # Count spaces immediately before the '#'
        pre_spaces = 0
        i = hash_idx - 1
        while i >= 0 and text[i] == ' ':
            pre_spaces += 1
            i -= 1
        if pre_spaces < min_spaces:
            msg = "Inline comments should be separated from code by at least {} spaces".format(min_spaces)
            p = _make_problem(line_no, hash_idx + 1, msg)
            if p:
                problems.append(p)

    return problems
