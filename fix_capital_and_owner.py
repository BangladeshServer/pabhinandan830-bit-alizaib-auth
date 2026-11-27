import os
import re

ROOT = r'e:\SRC\WEBSITE\keyuath\keyuath'

# TASK 1: Revert all "Auth" mentions back to the original product name / "AUTH"
print('=== TASK 1: REVERTING Auth -> AUTH (global) ===')
total_reverts = 0
changed_files = 0
for dirpath, _, files in os.walk(ROOT):
    if any(skip in dirpath for skip in ['.git', 'node_modules', '__pycache__', '.venv', '.tox']):
        continue
    for fname in files:
        if fname.endswith(('.py', '.html', '.css', '.js', '.md', '.txt', '.json', '.sql', '.hpp', '.cs', '.java', '.yaml', '.yml', '.ini', '.cfg')):
            fp = os.path.join(dirpath, fname)
            try:
                with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                    s = f.read()
            except Exception:
                continue
            if 'Auth' not in s:
                continue
            # 1) alizaibAuth  ->  alizaibAuth
            s2, n1 = re.subn(r'ALIZAIB\s+Auth', 'alizaibAuth', s)
            # 2) <space>Auth  (like word after ALIZAIB if 1 missed)
            s2, n2 = re.subn(r'(?<=[A-Za-z0-9_ ])Auth(?!\w)', 'Auth', s2)
            # 3) standalone Auth (logo class attribute)
            s2, n3 = re.subn(r'\bAuth\b', 'Auth', s2)
            total = n1 + n2 + n3
            if total and s2 != s:
                with open(fp, 'w', encoding='utf-8') as f:
                    f.write(s2)
                total_reverts += total
                changed_files += 1
                print(f'  [{n1+n2+n3}] {fp}')
print(f'Total Auth tokens reverted: {total_reverts} across {changed_files} files')

# TASK 2: Scrub remaining "Master Owner (alizaib)" message strings and standalone "alizaib" owner-role references
# These are the messages that still show "(alizaib)" in the UI like the screenshot toast
print('\n=== TASK 2: REMOVING HARDCODED old-owner "alizaib" from user-facing owner-restriction messages ===')

BAD_OWNER_PATTERNS = [
    # "Only Master Owner (role='owner')" -> "Only Master Owner (role='owner')"
    (r'(?i)Only\s+(the\s+)?(Root\s+)?Master\s+Owner\s*\(\s*alizaib\s*\)',
     "Only Master Owner (role='owner')"),
    # "reserved for Master Owner accounts (role="owner")" -> "reserved for Master Owner accounts"
    (r'(?i)reserved\s+for\s+Master\s+Owner\s*\(\s*alizaib\s*\)',
     'reserved for Master Owner accounts (role="owner")'),
    # "contact the Master Owner"
    (r'(?i)contact\s+the\s+Master\s+Owner\s*\(\s*alizaib\s*\)',
     'contact the Master Owner'),
    # "GO TO OWNER" -> leave as-is
]

fixes_total = 0
files_fixed = 0
for dirpath, _, files in os.walk(ROOT):
    if any(skip in dirpath for skip in ['.git', 'node_modules', '__pycache__', '.venv', '.tox']):
        continue
    for fname in files:
        if fname.endswith(('.py', '.html', '.css', '.js', '.md', '.txt', '.json')):
            fp = os.path.join(dirpath, fname)
            try:
                with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                    s = f.read()
            except Exception:
                continue
            orig = s
            file_hits = 0
            for pattern, repl in BAD_OWNER_PATTERNS:
                s, n = re.subn(pattern, repl, s)
                file_hits += n
            if file_hits:
                with open(fp, 'w', encoding='utf-8') as f:
                    f.write(s)
                fixes_total += file_hits
                files_fixed += 1
                print(f'  [{file_hits} msg fixes] {fp}')
print(f'Total hardcoded "(alizaib)" owner-message strings scrubbed: {fixes_total} in {files_fixed} files')

# TASK 3: Final diagnostic — any remaining "(alizaib)" owner references?
print('\n=== TASK 3: DIAGNOSTIC — remaining "(alizaib)" in code ===')
leftover = 0
for dirpath, _, files in os.walk(ROOT):
    if any(skip in dirpath for skip in ['.git', 'node_modules', '__pycache__', '.venv', '.tox']):
        continue
    for fname in files:
        if fname.endswith(('.py', '.html', '.css', '.js', '.md', '.txt', '.json')):
            fp = os.path.join(dirpath, fname)
            try:
                with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
            except Exception:
                continue
            for i, line in enumerate(lines, 1):
                if '(alizaib)' in line or '( alizaib )' in line:
                    # Ignore alizaibAuth brand
                    if 'alizaibAuth' in line or 'alizaib auth' in line.lower():
                        continue
                    leftover += 1
                    print(f'  LEFTOVER @ {fp}:{i} -> {line.strip()[:200]}')
print(f'Leftover "(alizaib)" references: {leftover}')
print('\nDONE scan-and-fix.')
