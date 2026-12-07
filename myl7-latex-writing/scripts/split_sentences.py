#!/usr/bin/env python3
"""Reformat LaTeX source to one sentence per line.

Suggest line breaks after sentence punctuation in prose. Review --diff in context before writing.
Track standard math delimiters, comments, and common literal environments across lines.
"""

import argparse
import difflib
import os
import re
import shutil
import sys

ABBR = {
    'e.g', 'i.e', 'cf', 'vs', 'etc', 'al', 'et', 'resp', 'approx', 'ca', 'viz',
    'vol', 'no', 'pp', 'a.k.a', 'w.r.t', 'U.S',
    'Fig', 'Figs', 'Eq', 'Eqs', 'Sec', 'Secs', 'Tab', 'Tabs', 'App', 'Alg',
    'Thm', 'Lem', 'Def', 'Cor', 'Prop', 'Ref', 'Refs',
    'Dr', 'Mr', 'Mrs', 'Ms', 'Prof', 'St', 'Inc', 'Ltd', 'Co', 'Jr', 'Sr',
}

# Keep closing quotation marks with the sentence.
BREAK = re.compile(r'(?P<punct>[.?!])["”’\']*(?P<gap>[ ]+)(?=[\w“‘\\$(\[`"\'])')


def token_before(line, i):
    """The word ending just before the period at index i."""
    j = i
    while j > 0 and (line[j - 1].isalnum() or line[j - 1] in '.-'):
        j -= 1
    return line[j:i]


ENVIRONMENT = re.compile(r'\\begin\{(verbatim\*?|Verbatim|lstlisting|minted|tabular\*?|tabularx|longtable|array|equation\*?|align\*?|alignat\*?|gather\*?|multline\*?|displaymath|math)\}')
TOKEN = re.compile(r'\\[a-zA-Z]+|\\.|\$\$?|%')


def prose_mask(line, closing):
    """Mark protected spans with spaces, preserving source offsets."""
    chars = list(line)
    pos = 0
    while pos < len(line):
        start = pos
        if closing and closing.startswith(r'\end{'):
            end = line.find(closing, pos)
            pos = len(line) if end < 0 else end + len(closing)
            if end >= 0:
                closing = None
        else:
            token = TOKEN.search(line, pos)
            if not token:
                if closing:
                    chars[pos:] = ' ' * (len(line) - pos)
                break
            pos = token.end()
            value = token[0]
            if not closing:
                start = token.start()
            if value == '%':
                pos = len(line)
            elif closing:
                if value == closing:
                    closing = None
            elif value in ('$', '$$', r'\(', r'\['):
                closing = {r'\(': r'\)', r'\[': r'\]'}.get(value, value)
            elif value == r'\verb':
                pos += line[pos:pos+1] == '*'
                if pos < len(line):
                    end = line.find(line[pos], pos + 1)
                    pos = len(line) if end < 0 else end + 1
            elif value == r'\begin' and (env := ENVIRONMENT.match(line, start)):
                closing = r'\end{' + env[1] + '}'
                pos = env.end()
            else:
                continue
        chars[start:pos] = ' ' * (pos - start)
    return ''.join(chars), closing


def split_line(line, mask):
    # Table rows keep their cells intact.
    if '&' in line and line.rstrip().endswith('\\\\'):
        return line, 0

    pieces = []
    pos = 0
    for m in BREAK.finditer(line):
        i = m.start()
        if mask[i] == ' ' or (i > 0 and line[i - 1] == '\\'):
            continue
        if m['punct'] == '.':
            word = token_before(line, i)
            if word in ABBR or (len(word) == 1 and word.isalpha()) or line[:i].endswith('..'):
                continue
        pieces.append(line[pos:m.start('gap')])
        pos = m.end()
    if not pieces:
        return line, 0
    pieces.append(line[pos:])
    return '\n'.join(pieces), len(pieces) - 1


def validate_reflow(before, after):
    def normalize(text):
        return re.sub(r'[ \r\n]+', ' ', text)

    def blank_positions(text):
        # Identify each blank line by the amount of preceding non-whitespace text.
        offsets = []
        offset = 0
        for line in text.splitlines():
            content = line.split()
            if not content:
                offsets.append(offset)
            offset += sum(map(len, content))
        return offsets

    if normalize(before) != normalize(after):
        raise SystemExit('Validation failed: text or token spacing changed')
    if blank_positions(before) != blank_positions(after):
        raise SystemExit('Validation failed: a blank line moved, appeared, or disappeared')
    if before.endswith(('\r', '\n')) != after.endswith(('\r', '\n')):
        raise SystemExit('Validation failed: final newline changed')


def process(path, check, backup, show_diff=False):
    with open(path, encoding='utf-8', newline='') as f:
        src = f.read()

    out = []
    breaks = 0
    first_ending = re.search(r'\r\n|\n|\r', src)
    preferred_ending = first_ending[0] if first_ending else '\n'
    closing = None
    for line in src.splitlines(keepends=True):
        body = line.rstrip('\r\n')
        ending = line[len(body):]
        mask, closing = prose_mask(body, closing)
        new, n = split_line(body, mask)
        out.append(new.replace('\n', ending or preferred_ending) + ending)
        breaks += n
    dst = ''.join(out)

    if show_diff:
        for part in difflib.unified_diff(src.splitlines(), dst.splitlines(),
                                         fromfile=path, tofile=path, lineterm=''):
            print(part)
        return

    summary = (f'{breaks} line break(s), '
               f'{len(src.splitlines())} -> {len(dst.splitlines())} lines')
    if check or breaks == 0:
        print(f"{path}: {'would add' if check else 'added'} {summary}")
        return

    validate_reflow(src, dst)

    if backup:
        try:
            with open(path, 'rb') as original, open(path + '.bak', 'xb') as saved:
                shutil.copyfileobj(original, saved)
        except FileExistsError:
            raise SystemExit(f'{path}.bak already exists. Preserve it or use --no-backup with a separate snapshot.')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(dst)
    print(f'{path}: added {summary}')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--diff', action='store_true',
                    help='print proposed changes without writing')
    ap.add_argument('--check', action='store_true',
                    help='report what would change, write nothing')
    ap.add_argument('--no-backup', action='store_true',
                    help='do not write a .bak copy')
    ap.add_argument('--verify-against', metavar='ORIGINAL',
                    help='validate one formatted file against a prior snapshot without writing')
    args = ap.parse_args()
    if args.verify_against is not None:
        if len(args.files) != 1 or args.check or args.diff or args.no_backup:
            ap.error('--verify-against takes one formatted file and no other modes')
        if os.path.samefile(args.verify_against, args.files[0]):
            ap.error('the original and formatted file must be separate files')
        with open(args.verify_against, encoding='utf-8', newline='') as original:
            with open(args.files[0], encoding='utf-8', newline='') as formatted:
                validate_reflow(original.read(), formatted.read())
        print('Validation passed: text and paragraph boundaries preserved')
        return
    for path in args.files:
        process(path, args.check, not args.no_backup, args.diff)


if __name__ == '__main__':
    main()
