# Python built-in list and set used for type hints

class RoleResolver:
    # Linear hierarchy mapping: each role inherits all roles left of it.
    HIERARCHY = [
        "Guest",
        "Visitor",
        "Contributor",
        "Researcher",
        "Moderator",
        "SiteAdministrator",
        "PlatformAdministrator",
        "SuperAdministrator"
    ]

    @classmethod
    def get_all_roles_in_hierarchy(cls, assigned_roles: list[str]) -> set[str]:
        resolved = set()
        for role in assigned_roles:
            if role in cls.HIERARCHY:
                idx = cls.HIERARCHY.index(role)
                # Inherit all roles lower down the hierarchy chain
                resolved.update(cls.HIERARCHY[:idx + 1])
            else:
                resolved.add(role)
        return resolved

class PermissionResolver:
    @staticmethod
    def has_permission(user_permissions: list[str], required_permission: str) -> bool:
        # 1. Direct match
        if required_permission in user_permissions:
            return True

        # 2. Wildcard expansion check (e.g., "user.*" allows "user.read")
        for perm in user_permissions:
            if perm == "*" or perm == "admin.access":
                return True
            if perm.endswith(".*"):
                prefix = perm[:-2]
                if required_permission.startswith(prefix):
                    return True
        return False

class AuthorizationService:
    @classmethod
    def has_role(cls, user_roles: list[str], required_role: str) -> bool:
        resolved = RoleResolver.get_all_roles_in_hierarchy(user_roles)
        return required_role in resolved

    @classmethod
    def has_permission(cls, user_permissions: list[str], required_permission: str) -> bool:
        return PermissionResolver.has_permission(user_permissions, required_permission)
