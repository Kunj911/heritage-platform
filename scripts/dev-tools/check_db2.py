import sqlite3, uuid
conn = sqlite3.connect('local.db')
av = conn.execute('SELECT version_num FROM alembic_version').fetchall()
print('Alembic version:', av)
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
print('Table count:', len(tables))

ur = conn.execute('SELECT user_id, role_id FROM user_roles').fetchall()
print('User-Roles:', ur)

# Check users and roles
users = conn.execute('SELECT id, email FROM users').fetchall()
print('Users:', len(users), [u[1] for u in users])

roles = conn.execute('SELECT id, name FROM roles').fetchall()
print('Roles:', len(roles))

conn.close()
