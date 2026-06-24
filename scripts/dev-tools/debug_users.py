import sqlite3
conn = sqlite3.connect('local.db')

# Check raw data
users = conn.execute('SELECT id, email FROM users').fetchall()
print('Users:')
for u in users:
    print(f'  {repr(u[0])}, {u[1]}')

ur = conn.execute('SELECT user_id, role_id FROM user_roles').fetchall()
print('\nUser-Roles:')
for u in ur:
    print(f'  {repr(u[0])}, {repr(u[1])}')

# Try the join
join = conn.execute('''
    SELECT u.id, u.email, r.name 
    FROM users u 
    JOIN user_roles ur ON u.id = ur.user_id 
    JOIN roles r ON r.id = ur.role_id
''').fetchall()
print(f'\nJoin result ({len(join)} rows):')
for j in join:
    print(f'  {j}')

conn.close()
