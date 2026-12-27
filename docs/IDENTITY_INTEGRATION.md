# Fayvad Identity integration (draft)

**Status:** Contract draft — fill in from Fayvad Identity API/JWT docs (decision **1c**).

## Purpose

Fayvad Intelligence must not operate a parallel user-password system. Fayvad Identity is the intended authority for users, organisations, memberships, entitlements, and service identities.

Until the contract is signed off, **`StubIdentityBackend`** resolves **application API keys** stored in this platform (M1-lite).

## Adapter port

All backends implement `core.interfaces.identity.IdentityBackend`:

- `authenticate_service_api_key(raw_key) -> ResolvedIdentity | None`

Future methods (to specify):

- `authenticate_bearer_jwt(token) -> ResolvedIdentity | None`
- `introspect_token(token) -> ...` (if opaque tokens)

## `ResolvedIdentity` fields

| Field | Meaning |
|--------|---------|
| `subject_type` | `user` or `service` |
| `subject_id` | Stable id from Identity (or local app pk for stub) |
| `organisation_id` | Organisation slug or external id (TBD) |
| `workspace_id` | Workspace slug or external id (TBD) |
| `roles` | Platform RBAC slugs (§6.3 intel.md) |
| `entitlements` | Commercial/feature flags from Identity |
| `application_id` | Consuming app, when applicable |

**Rule:** Client-supplied organisation/workspace ids are hints only; authorisation uses server-resolved context.

## Open questions (needs Fayvad Identity input)

1. Token format: JWT vs opaque? Issuer, audience, clock skew.
2. JWKS URL and rotation.
3. Claims mapping: org, workspace, roles, entitlements.
4. Service identity vs user-delegated tokens for app-to-app calls.
5. Revocation: short TTL only, or introspection/revocation endpoint?
6. EEA/UK data-region rules for token validation endpoints.

## Configuration

```env
FAYVAD_IDENTITY_ISSUER=
FAYVAD_IDENTITY_JWKS_URL=
FAYVAD_IDENTITY_AUDIENCE=fayvad-intelligence
IDENTITY_BACKEND=apps.identity_integration.backends.stub.StubIdentityBackend
```

When ready:

```env
IDENTITY_BACKEND=apps.identity_integration.backends.fayvad.FayvadIdentityBackend
```

## Stub behaviour (current)

- API key header: `Authorization: Bearer fi_<secret>`
- Key hashed at rest; prefix indexed for lookup.
- Roles stored on `APIKey.roles` JSON until Identity entitlements replace them.