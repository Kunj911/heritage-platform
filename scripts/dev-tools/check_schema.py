import sqlite3
conn = sqlite3.connect('local.db')

# Check key table schemas
for table in ['users', 'user_roles', 'roles', 'role_permissions', 'persons']:
    info = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    print(f'\n{table}:')
    for col in info:
        print(f'  {col}')

conn.close()
