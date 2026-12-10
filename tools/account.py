# -*- coding: utf-8 -*-
"""Accounts for the locked courses (the login in apps/worker/index.js).

    python tools/account.py list                         who has an account, and which books each can open
    python tools/account.py add <name> <book> [<book>]   new account (asks for a password), e.g. add uddam it/assurance
    python tools/account.py books <name> <book> [...]    change which books an account can open ("*" = all)
    python tools/account.py password <name>              set a new password (signs that account out everywhere)
    python tools/account.py remove <name>                delete an account (it is signed out at once)
    python tools/account.py push                         send the accounts to the live Worker (secret ACCOUNTS)
    python tools/account.py new-session-secret           new SESSION_SECRET on the live Worker (signs everyone out)
    python tools/account.py dev-vars                     write .dev.vars for `npx wrangler dev` (git-ignored)

The list lives outside the repo, in ~/.studybook-web/accounts.json. Only password hashes are stored
(PBKDF2-SHA256, 100000 rounds, the most the Worker supports). Changes reach the site only after `push`.
"""
import base64
import getpass
import hashlib
import io
import json
import os
import re
import secrets
import subprocess
import sys

STORE = os.path.join(os.path.expanduser('~'), '.studybook-web', 'accounts.json')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(REPO, 'apps', 'web')
ITERATIONS = 100000
NAME = re.compile(r'^[a-z0-9][a-z0-9._-]{1,31}$')


def load():
    if not os.path.isfile(STORE):
        return {}
    return json.load(io.open(STORE, encoding='utf-8'))


def save(accounts):
    os.makedirs(os.path.dirname(STORE), mode=0o700, exist_ok=True)
    tmp = STORE + '.tmp'
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with io.open(fd, 'w', encoding='utf-8') as f:
        json.dump(accounts, f, indent=1, sort_keys=True)
    os.replace(tmp, STORE)


def locked_books():
    found = []
    for here, dirs, files in os.walk(WEB):
        dirs.sort()
        if 'book.json' in files:
            try:
                if json.load(io.open(os.path.join(here, 'book.json'), encoding='utf-8')).get('locked'):
                    found.append(os.path.relpath(here, WEB).replace(os.sep, '/'))
            except ValueError:
                pass
    return found


def check_books(books):
    known = locked_books()
    for b in books:
        if b != '*' and b not in known:
            print(f'Note: {b} is not a locked book on this machine (locked books here: {", ".join(known) or "none"}).')
            print('      The Worker only locks the books named in LOCKED in apps/worker/index.js.')


def ask_password():
    while True:
        pw = getpass.getpass('Password (12 or more characters): ')
        if len(pw) < 12:
            print('Too short.')
            continue
        if getpass.getpass('Same password again: ') != pw:
            print('The two passwords are not the same.')
            continue
        return pw


def hashed(pw):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', pw.encode('utf-8'), salt, ITERATIONS, 32)
    return {'salt': base64.b64encode(salt).decode(), 'hash': base64.b64encode(digest).decode(), 'iter': ITERATIONS}


def need(accounts, name):
    if name not in accounts:
        sys.exit(f'No account called {name}. See: python tools/account.py list')


def wrangler_secret(key, value):
    r = subprocess.run(['npx', 'wrangler', 'secret', 'put', key], input=value, text=True, cwd=REPO)
    if r.returncode:
        sys.exit(f'wrangler could not set {key}.')
    print(f'{key} is set on the live Worker.')


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    accounts = load()
    if cmd == 'list':
        if not accounts:
            print('No accounts yet.')
        for name in sorted(accounts):
            print(f'{name:<20} can open: {", ".join(accounts[name].get("books") or []) or "nothing"}')
        print(f'Locked books on this machine: {", ".join(locked_books()) or "none"}')
    elif cmd == 'add' and len(args) >= 2:
        name = args[0].lower()
        if not NAME.match(name):
            sys.exit('A name is 2 to 32 characters: a-z, 0-9, dot, dash or underscore.')
        if name in accounts:
            sys.exit(f'{name} already has an account.')
        check_books(args[1:])
        accounts[name] = dict(hashed(ask_password()), books=sorted(set(args[1:])))
        save(accounts)
        print(f'Added {name}. Run: python tools/account.py push')
    elif cmd == 'books' and len(args) >= 2:
        need(accounts, args[0])
        check_books(args[1:])
        accounts[args[0]]['books'] = sorted(set(args[1:]))
        save(accounts)
        print(f'{args[0]} can open: {", ".join(accounts[args[0]]["books"])}. Run: python tools/account.py push')
    elif cmd == 'password' and len(args) == 1:
        need(accounts, args[0])
        accounts[args[0]].update(hashed(ask_password()))
        save(accounts)
        print(f'New password for {args[0]}. Run: python tools/account.py push')
    elif cmd == 'remove' and len(args) == 1:
        need(accounts, args[0])
        del accounts[args[0]]
        save(accounts)
        print(f'Removed {args[0]}. Run: python tools/account.py push')
    elif cmd == 'push':
        wrangler_secret('ACCOUNTS', json.dumps(accounts, separators=(',', ':'), sort_keys=True))
    elif cmd == 'new-session-secret':
        wrangler_secret('SESSION_SECRET', secrets.token_urlsafe(48))
    elif cmd == 'dev-vars':
        path = os.path.join(REPO, '.dev.vars')
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with io.open(fd, 'w', encoding='utf-8') as f:
            f.write(f'SESSION_SECRET={secrets.token_urlsafe(48)}\n')
            f.write(f"ACCOUNTS='{json.dumps(accounts, separators=(',', ':'), sort_keys=True)}'\n")
        print(f'Wrote {path} for npx wrangler dev.')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
