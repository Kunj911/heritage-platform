"""
Fix script: Seed roles/permissions and assign Visitor role to demo user.
Run: python fix_permissions.py
"""
import uuid
import sqlite3
import hashlib
import json

conn = sqlite3.connect('local.db')
cur = conn.cursor()

# 1. Check if permissions already exist
cur.execute("SELECT COUNT(*) FROM permissions")
perm_count = cur.fetchone()[0]

if perm_count == 0:
    print("Seeding permissions...")
    permissions_seed = [
        ("user.read", "Read user profile information"),
        ("user.create", "Create new users"),
        ("user.update", "Update user profile details"),
        ("user.delete", "Perform soft or hard delete of user accounts"),
        ("heritage.read", "Explore monument and intangible registry entries"),
        ("heritage.create", "Propose or register new heritage assets"),
        ("heritage.update", "Edit details of active heritage profiles"),
        ("heritage.delete", "Delete registry entries"),
        ("contribution.read", "View contribution status and details"),
        ("contribution.create", "Submit contributions"),
        ("contribution.update", "Modify draft contributions"),
        ("contribution.delete", "Revoke submitted contributions"),
        ("media.read", "View or retrieve media assets"),
        ("media.create", "Request upload paths and submit media attachments"),
        ("media.update", "Update file titles and tags"),
        ("media.delete", "Delete uploaded media files"),
        ("admin.access", "Access administrative dashboards and system metrics"),
    ]

    perm_ids = {}
    for name, desc in permissions_seed:
        pid = str(uuid.uuid4())
        cur.execute("INSERT INTO permissions (id, name, description) VALUES (?, ?, ?)", (pid, name, desc))
        perm_ids[name] = pid
        print(f"  Permission: {name} -> {pid[:8]}...")

    # 2. Seed roles
    print("\nSeeding roles...")
    roles_seed = [
        ("Guest", "Default unauthenticated or guest scope", None),
        ("Visitor", "Standard registered viewer", "Guest"),
        ("Contributor", "Users permitted to upload and propose contributions", "Visitor"),
        ("Researcher", "Verified academics and heritage field researchers", "Contributor"),
        ("Moderator", "Regional moderation group members", "Researcher"),
        ("SiteAdministrator", "Heritage monument managers and local leads", "Moderator"),
        ("PlatformAdministrator", "System administrators and engineering staff", "SiteAdministrator"),
        ("SuperAdministrator", "Full system platform root owner", "PlatformAdministrator"),
    ]

    role_ids = {}
    for name, desc, parent_name in roles_seed:
        rid = str(uuid.uuid4())
        parent_id = role_ids.get(parent_name) if parent_name else None
        cur.execute("INSERT INTO roles (id, name, description, parent_role_id) VALUES (?, ?, ?, ?)",
                    (rid, name, desc, parent_id))
        role_ids[name] = rid
        print(f"  Role: {name} -> {rid[:8]}...")

    # 3. Assign permissions to roles
    print("\nAssigning permissions to roles...")
    guest_perms = ["heritage.read", "media.read"]
    visitor_perms = guest_perms + ["user.read", "user.update"]
    contributor_perms = visitor_perms + ["contribution.create", "contribution.read", "contribution.update", "media.create", "media.update"]
    researcher_perms = contributor_perms + ["heritage.create"]
    moderator_perms = researcher_perms + ["contribution.update", "contribution.delete", "media.delete"]
    site_admin_perms = moderator_perms + ["heritage.update", "heritage.delete", "user.read"]
    platform_admin_perms = site_admin_perms + ["user.create", "user.update", "user.delete", "admin.access"]
    super_admin_perms = platform_admin_perms

    role_perm_mappings = {
        "Guest": list(dict.fromkeys(guest_perms)),
        "Visitor": list(dict.fromkeys(visitor_perms)),
        "Contributor": list(dict.fromkeys(contributor_perms)),
        "Researcher": list(dict.fromkeys(researcher_perms)),
        "Moderator": list(dict.fromkeys(moderator_perms)),
        "SiteAdministrator": list(dict.fromkeys(site_admin_perms)),
        "PlatformAdministrator": list(dict.fromkeys(platform_admin_perms)),
        "SuperAdministrator": list(dict.fromkeys(super_admin_perms)),
    }

    for r_name, p_names in role_perm_mappings.items():
        for p_name in p_names:
            cur.execute("INSERT INTO role_permissions (role_id, permission_id) VALUES (?, ?)",
                        (role_ids[r_name], perm_ids[p_name]))
        print(f"  {r_name}: {len(p_names)} permissions assigned")

else:
    print(f"Permissions already exist ({perm_count} rows), skipping seed.")

# 4. Assign Visitor role to demo user
print("\nAssigning Visitor role to demo user...")
cur.execute("SELECT id FROM users WHERE email = 'demo@familyheritage.com'")
user_row = cur.fetchone()
if user_row:
    user_id = user_row[0]
    cur.execute("SELECT id FROM roles WHERE name = 'Visitor'")
    role_row = cur.fetchone()
    if role_row:
        role_id = role_row[0]
        # Check if already assigned
        cur.execute("SELECT COUNT(*) FROM user_roles WHERE user_id = ? AND role_id = ?", (user_id, role_id))
        if cur.fetchone()[0] == 0:
            cur.execute("INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)", (user_id, role_id))
            print(f"  Visitor role ({role_id[:8]}...) assigned to user {user_id[:8]}...")
        else:
            print("  Visitor role already assigned.")
    else:
        print("  ERROR: Visitor role not found!")
else:
    print("  ERROR: Demo user not found!")

conn.commit()
conn.close()
print("\nDone! Permissions and roles seeded successfully.")
print("The demo user now has the 'Visitor' role with 'heritage.read' permission.")
print("Please restart the backend server for changes to take effect.")
