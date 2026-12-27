# tests/_doc_check.py
# Checks that README.md, docs/CODE_MAP.md, docs/EXPLAIN.md and AGENTS.md match the code.
# It changes nothing. Run it from the project root: python tests/_doc_check.py
# It prints one line per problem, then OK or FAILED, and exits with 1 on FAILED.
# docs/TO-DO-LIST.md and docs/AI_LOG.md are history files and are not checked for old words.

import os
import re
import sys

DOC_FILES = ['README.md', 'docs/CODE_MAP.md', 'docs/EXPLAIN.md', 'AGENTS.md']
OLD_WORDS = [
    'AUTH_PROVIDER', 'ProfilePickerAuth', 'AuthProvider', 'local_auth', 'auth/base',
    'other_college', 'From other colleges', 'other colleges', 'app/colleges',
    'login.html', 'signup.html', 'base.css', 'layout.css', 'cards.css', 'forms.css',
    'get_discover_listings', 'get_my_listings', 'get_other_college_listings',
    'app/seed/colleges', 'app/seed/users', 'app/seed/listings',
]
problems = []


def read_text(path):
    with open(path, encoding='utf-8-sig') as handle:
        return handle.read().replace('\r\n', '\n')


def files_on_disk():
    found = ['tests/show_page.py', 'tests/check_flow.py']
    for folder, dirs, names in os.walk('app'):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for name in names:
            if name.endswith('.py') or name.endswith('.html') or name.endswith('.css'):
                found.append((folder + '/' + name).replace('\\', '/'))
    return sorted(found)


def check_documents_exist():
    for name in DOC_FILES:
        if os.path.exists(name) is False:
            problems.append(name + ' does not exist')


def check_explain_lists_every_file():
    documented = []
    for line in read_text('docs/EXPLAIN.md').split('\n'):
        if re.match(r'^[A-Za-z0-9_./-]+\.(py|html|css)$', line.strip()):
            documented.append(line.strip())
    on_disk = files_on_disk()
    for path in on_disk:
        if path not in documented:
            problems.append('docs/EXPLAIN.md has no block for ' + path)
    for path in documented:
        if path not in on_disk:
            problems.append('docs/EXPLAIN.md describes a file that does not exist: ' + path)
    if len(documented) != len(set(documented)):
        problems.append('docs/EXPLAIN.md lists at least one file twice')


def check_paths_in_documents():
    for name in DOC_FILES:
        for number, line in enumerate(read_text(name).split('\n'), 1):
            for path in re.findall(r'`(app/[A-Za-z0-9_./-]+)`', line):
                if os.path.exists(path) is False:
                    problems.append(name + ':' + str(number) + ' mentions a path that does not exist: ' + path)


def check_old_words():
    for name in DOC_FILES:
        for number, line in enumerate(read_text(name).split('\n'), 1):
            for word in OLD_WORDS:
                if word in line:
                    problems.append(name + ':' + str(number) + ' still mentions removed item: ' + word)


def all_function_names():
    names = []
    for path in files_on_disk():
        if path.endswith('.py'):
            for line in read_text(path).split('\n'):
                match = re.match(r'^\s*def (\w+)\(', line)
                if match:
                    names.append(match.group(1))
    return names


def check_function_contract_in_agents():
    section = False
    defined = all_function_names()
    for number, line in enumerate(read_text('AGENTS.md').split('\n'), 1):
        if line.startswith('## '):
            section = line.startswith('## Functions other people call')
        if section:
            for name in re.findall(r'`([a-z_]+)\(', line):
                if name not in defined:
                    problems.append('AGENTS.md:' + str(number) + ' lists a function that does not exist: ' + name)


def check_page_tokens_in_agents():
    in_section = False
    listed = {}
    for line in read_text('AGENTS.md').split('\n'):
        if line.startswith('## '):
            in_section = line.startswith('## Pages in')
        if in_section and line.startswith('- `'):
            page = re.match(r'- `([a-z_]+)`', line).group(1)
            after_colon = line.split(':', 1)[1] if ':' in line else ''
            listed[page] = sorted(re.findall(r'`([a-z_]+)`', after_colon))
    for name in sorted(os.listdir('app/web/pages')):
        page = name.replace('.html', '')
        tokens = sorted(set(re.findall(r'\{\{([a-z_]+)\}\}', read_text('app/web/pages/' + name))))
        if 'header' in tokens:
            tokens.remove('header')
        if page not in listed:
            problems.append('AGENTS.md does not list page ' + page)
        elif page != 'header' and listed[page] != tokens:
            problems.append('AGENTS.md tokens for page ' + page + ' are ' + str(listed[page]) + ' but the template uses ' + str(tokens))
    for page in listed:
        if os.path.exists('app/web/pages/' + page + '.html') is False:
            problems.append('AGENTS.md lists page ' + page + ' but app/web/pages/' + page + '.html does not exist')


def main():
    check_documents_exist()
    if len(problems) == 0:
        check_explain_lists_every_file()
        check_paths_in_documents()
        check_old_words()
        check_function_contract_in_agents()
        check_page_tokens_in_agents()
    for problem in problems:
        print('PROBLEM: ' + problem)
    if len(problems) == 0:
        print('OK: documents match the code')
        return 0
    print('FAILED: ' + str(len(problems)) + ' problem(s)')
    return 1


if __name__ == '__main__':
    sys.exit(main())
