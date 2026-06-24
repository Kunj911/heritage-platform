import sqlite3
conn = sqlite3.connect('local.db')
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [t[0] for t in cur.fetchall()]
print(f"Tables: {len(tables)}")

# Check roles/permissions
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM \"{t}\"")
    c = cur.fetchone()[0]
    if t in ('roles', 'permissions', 'user_roles', 'role_permissions', 'users'):
        print(f"  {t}: {c} rows")
        if c > 0:
            cur.execute(f"SELECT * FROM \"{t}\" LIMIT 5")
            for row in cur.fetchall():
                print(f"    {row}")

conn.close()
