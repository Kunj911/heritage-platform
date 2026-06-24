import sqlite3

conn = sqlite3.connect('local.db')
cur = conn.cursor()

# Remove duplicate role_permission entries
cur.execute("""
    DELETE FROM role_permissions WHERE rowid NOT IN (
        SELECT MIN(rowid) FROM role_permissions GROUP BY role_id, permission_id
    )
""")
print(f"Removed {cur.rowcount} duplicates")

guest_perms = ["heritage.read", "media.read"]
visitor_perms = guest_perms + ["user.read", "user.update"]
contributor_perms = visitor_perms + ["contribution.create", "contribution.read", "contribution.update", "media.create", "media.update"]
researcher_perms = contributor_perms + ["heritage.create"]
moderator_perms = list(dict.fromkeys(researcher_perms + ["contribution.update", "contribution.delete", "media.delete"]))
site_admin_perms = list(dict.fromkeys(moderator_perms + ["heritage.update", "heritage.delete", "user.read"]))
platform_admin_perms = list(dict.fromkeys(site_admin_perms + ["user.create", "user.update", "user.delete", "admin.access"]))
super_admin_perms = platform_admin_perms

mappings = {
    "Guest": guest_perms,
    "Visitor": visitor_perms,
    "Contributor": contributor_perms,
    "Researcher": researcher_perms,
    "Moderator": moderator_perms,
    "SiteAdministrator": site_admin_perms,
    "PlatformAdministrator": platform_admin_perms,
    "SuperAdministrator": super_admin_perms,
}

for r_name, p_names in mappings.items():
    cur.execute("SELECT id FROM roles WHERE name = ?", (r_name,))
    row = cur.fetchone()
    if not row:
        continue
    rid = row[0]
    for p_name in p_names:
        cur.execute("SELECT id FROM permissions WHERE name = ?", (p_name,))
        prow = cur.fetchone()
        if not prow:
            continue
        pid = prow[0]
        try:
            cur.execute("INSERT INTO role_permissions (role_id, permission_id) VALUES (?, ?)", (rid, pid))
        except sqlite3.IntegrityError:
            pass
    print(f"  {r_name}: {len(p_names)} perms")

# Assign Visitor role to demo user
cur.execute("SELECT id FROM users WHERE email = 'demo@familyheritage.com'")
u = cur.fetchone()
if u:
    cur.execute("SELECT id FROM roles WHERE name = 'Visitor'")
    r = cur.fetchone()
    if r:
        cur.execute("INSERT OR IGNORE INTO user_roles (user_id, role_id) VALUES (?, ?)", (u[0], r[0]))
        print(f"Demo user assigned Visitor role")
    else:
        print("ERROR: Visitor role not found")
else:
    print("ERROR: Demo user not found")

conn.commit()
conn.close()
print("Done!")
