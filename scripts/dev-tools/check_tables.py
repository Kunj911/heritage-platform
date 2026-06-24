import sqlite3
conn = sqlite3.connect('local.db')
tables = ['user_roles', 'role_permissions', 'roles', 'permissions', 'users']
for t in tables:
    cols = conn.execute(f'PRAGMA table_info("{t}")').fetchall()
    print(f'{t}:')
    for c in cols:
        print(f'  {c[1]} ({c[2]})')
    rows = conn.execute(f'SELECT * FROM "{t}" LIMIT 3').fetchall()
    for r in rows:
        print(f'  -> {r}')
    print()
conn.close()
