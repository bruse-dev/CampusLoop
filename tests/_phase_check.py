# tests/_phase_check.py
# Checks that cleanup phases 1 to N were done correctly. It changes nothing.
# Run from the project root: python tests/_phase_check.py 3   (phase ids: 1, 1b, 2, 3, 4, 5, 6, 7)
# Phase N includes every check of the earlier phases, so an old phase cannot be undone by a later one.
# Prints one PASS or FAIL line per check, then PHASE N OK or PHASE N FAILED (exit code 1).

import os
import re
import sys

results = []


def read_text(path):
    with open(path, encoding='utf-8-sig') as handle:
        return handle.read().replace('\r\n', '\n')


def source_files(extensions):
    found = []
    for folder, dirs, names in os.walk('app'):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for name in names:
            if os.path.splitext(name)[1] in extensions:
                found.append((folder + '/' + name).replace('\\', '/'))
    if '.py' in extensions:
        found.append('tests/check_flow.py')
        found.append('tests/show_page.py')
    return sorted(found)


def record(passed, message):
    results.append(passed)
    if passed:
        print('PASS: ' + message)
    else:
        print('FAIL: ' + message)


def must_be_absent(path):
    record(os.path.exists(path) is False, 'does not exist: ' + path)


def must_exist(path):
    record(os.path.exists(path), 'exists: ' + path)


def text_must_be_absent(pattern, extensions):
    hits = []
    for path in source_files(extensions):
        for number, line in enumerate(read_text(path).split('\n'), 1):
            if re.search(pattern, line):
                hits.append(path + ':' + str(number))
    message = 'no source line matches ' + pattern
    if len(hits) > 0:
        message = message + '  <- found at ' + ', '.join(hits[:6])
    record(len(hits) == 0, message)


def text_must_be_present(path, text):
    found = os.path.exists(path) and text in read_text(path)
    record(found, path + ' contains: ' + text)


def phase_1():
    # login.html and signup.html were orphan pages in the beginner cleanup;
    # D5 replaced the profile picker with real password auth pages of those names.
    must_be_absent('app/colleges')
    text_must_be_absent(r'PRAGMA table_info|ALTER TABLE|busy_timeout', ['.py'])
    text_must_be_absent(r'\.auth-box|\.auth-link|auth-box|auth-link', ['.css', '.html', '.py'])
    text_must_be_present('app/db.py', 'executescript(SCHEMA)')
    text_must_be_present('app/db.py', 'timeout=5.0')
    text_must_be_present('app/db.py', 'BEGIN IMMEDIATE')
    text_must_be_present('app/db.py', 'quantity INTEGER NOT NULL DEFAULT 1')


def phase_1b():
    text_must_be_absent(r'^\s*(try|finally|except)\b', ['.py'])
    text_must_be_absent(r'[Ll]ogin and signup', ['.css', '.html', '.py'])
    for path in ['app/db.py', 'app/listings/repository.py', 'app/transactions/repository.py', 'app/users/repository.py']:
        text_must_be_present(path, 'from contextlib import closing')
    for path in ['app/db.py', 'app/listings/repository.py', 'app/transactions/repository.py', 'app/users/repository.py']:
        text = read_text(path)
        record('connection.close()' not in text, path + ' has no manual connection.close()')


def phase_2():
    text_must_be_absent(r'other_college|from_other_colleges|From other colleges', ['.py', '.html'])


def phase_3():
    must_be_absent('app/auth/base.py')
    must_be_absent('app/auth/local_auth.py')
    text_must_be_absent(r'AUTH_PROVIDER|ProfilePickerAuth|AuthProvider|get_auth_provider', ['.py'])
    text_must_be_absent(r'^class ', ['.py'])
    text_must_be_present('app/auth/service.py', "session.get('user_id')")
    text_must_be_present('app/auth/service.py', "session['user_id'] = user_id")
    # D5 replaced the profile-picker pop with a full session clear on sign-out.
    text_must_be_present('app/auth/service.py', 'session.clear()')


def phase_4():
    text_must_be_absent(r'get_discover_listings|get_my_listings', ['.py'])
    text_must_be_present('app/listings/service.py', 'def get_listing(')
    text_must_be_present('app/listings/service.py', 'def reserve_listing_in_write(')
    text_must_be_present('app/listings/service.py', 'def complete_listing_in_write(')
    text_must_be_present('app/listings/routes.py', 'get_listings_for_college')
    text_must_be_present('app/listings/routes.py', 'get_listings_by_owner')


def phase_5():
    must_be_absent('app/seed/colleges.py')
    must_be_absent('app/seed/users.py')
    must_be_absent('app/seed/listings.py')
    for name in ['add_colleges', 'add_users', 'add_listings', 'run_seed']:
        text_must_be_present('app/seed/run_seed.py', 'def ' + name + '(')


def phase_6():
    for name in ['base', 'layout', 'cards', 'forms']:
        must_be_absent('app/static/css/' + name + '.css')
    must_exist('app/static/css/style.css')
    text_must_be_absent(r'css/(base|layout|cards|forms)\.css', ['.html', '.py'])
    for name in sorted(os.listdir('app/web/pages')):
        text = read_text('app/web/pages/' + name)
        if 'stylesheet' in text:
            links = re.findall(r'<link rel="stylesheet" href="([^"]+)"', text)
            record(links == ['/static/css/style.css'], name + ' links exactly one stylesheet, /static/css/style.css')


def phase_7():
    todo = read_text('docs/TO-DO-LIST.md')
    sections = {}
    current = None
    for line in todo.split('\n'):
        match = re.match(r'^#{2,3} (\d+)\. ', line)
        if match:
            current = int(match.group(1))
            sections[current] = ''
        elif current is not None:
            sections[current] = sections[current] + line + '\n'
    for number in [4, 6, 7, 8, 9, 10, 11, 12, 13]:
        record(number in sections and 'OUT OF SCOPE' in sections[number], 'docs/TO-DO-LIST.md item ' + str(number) + ' is marked OUT OF SCOPE')
    record(14 in sections and 'RESOLVED' in sections[14], 'docs/TO-DO-LIST.md item 14 is marked RESOLVED')
    text_must_be_present('AGENTS.md', "own feature's repository")
    text_must_be_present('AGENTS.md', 'closing(')
    text_must_be_present('README.md', 'tests/_doc_check.py')
    done = os.popen(sys.executable + ' tests/_doc_check.py').read()
    record('OK: documents match the code' in done, 'tests/_doc_check.py reports OK')
    if 'OK: documents match the code' not in done:
        print(done)


PHASES = [('1', phase_1), ('1b', phase_1b), ('2', phase_2), ('3', phase_3), ('4', phase_4), ('5', phase_5), ('6', phase_6), ('7', phase_7)]


def main():
    ids = []
    for phase_id, function in PHASES:
        ids.append(phase_id)
    if len(sys.argv) != 2 or sys.argv[1] not in ids:
        print('Usage: python tests/_phase_check.py <phase: ' + ', '.join(ids) + '>')
        return 1
    last = sys.argv[1]
    for phase_id, function in PHASES:
        print('--- phase ' + phase_id + ' checks')
        function()
        if phase_id == last:
            break
    if all(results):
        print('PHASE ' + last + ' OK (' + str(len(results)) + ' checks)')
        return 0
    print('PHASE ' + last + ' FAILED (' + str(results.count(False)) + ' of ' + str(len(results)) + ' checks failed)')
    return 1


if __name__ == '__main__':
    sys.exit(main())
