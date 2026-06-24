"""
Fix UUID format inconsistency: migrate all 32-char hex UUIDs to 36-char with dashes.
Tables using Uuid type store as 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx' (32 chars)
Tables using String(36) store as 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx' (36 chars)
"""
import sqlite3, uuid, re

conn = sqlite3.connect('local.db')

def is_hex32(val):
    return isinstance(val, str) and len(val) == 32 and re.match(r'^[0-9a-f]+$', val, re.I)

def uuid_column(name, type_name):
    is_uuid = 'UUID' in type_name.upper() or 'VARCHAR(36)' in type_name.upper()
    is_fk = name.endswith('_id') or name == 'id' or name.startswith('role') or name.startswith('permission') or name.startswith('user')
    return is_uuid and is_fk

tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
fixed_any = False

for (tname,) in tables:
    cols = conn.execute(f'PRAGMA table_info("{tname}")').fetchall()
    uuid_cols = [(c[1], c[2]) for c in cols if uuid_column(c[1], c[2])]
    if not uuid_cols:
        continue
    rows = conn.execute(f'SELECT rowid, * FROM "{tname}"').fetchall()
    for row in rows:
        rowid = row[0]
        updates = {}
        for i, (cname, ctype) in enumerate(uuid_cols):
            val = row[i + 1]  # +1 because rowid is first
            if val and is_hex32(val):
                new_val = str(uuid.UUID(val))
                updates[cname] = new_val
        if updates:
            set_clause = ', '.join([f'"{c}" = ?' for c in updates])
            vals = list(updates.values())
            conn.execute(f'UPDATE "{tname}" SET {set_clause} WHERE rowid = ?', vals + [rowid])
            fixed_any = True
            print(f'  {tname}: row {rowid} -> {updates}')

if fixed_any:
    conn.commit()
    print('\nAll fixes applied!')
else:
    print('No fixes needed')

# Verify user join works
join = conn.execute('''SELECT u.id, u.email, r.name FROM users u JOIN user_roles ur ON u.id = ur.user_id JOIN roles r ON r.id = ur.role_id''').fetchall()
print(f'\nUser-Role join: {len(join)} rows')
for j in join:
    print(f'  {j}')

conn.close()
