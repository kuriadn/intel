from core.interfaces.identity import ResolvedIdentity

ROLE_PLATFORM_ADMIN = "platform_admin"
ROLE_ORG_ADMIN = "organisation_admin"
ROLE_WORKSPACE_ADMIN = "workspace_admin"
ROLE_DEVELOPER = "developer"
ROLE_ANALYST = "analyst"
ROLE_AGENT_OPERATOR = "agent_operator"
ROLE_READ_ONLY = "read_only"


def require_role(identity: ResolvedIdentity, *allowed: str) -> bool:
    if not allowed:
        return True
    role_set = set(identity.roles)
    return bool(role_set.intersection(allowed))