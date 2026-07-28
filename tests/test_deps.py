from types import SimpleNamespace

import pytest

from app.api import deps
from app.core.errors import AppError
from app.core.redis import RedisKeys
from app.core.security import create_access_token
from app.models.domain import User
from app.models.enums import Role
from tests.fakes import FakeDb, FakeRedis, ScalarResult, user


@pytest.mark.asyncio
async def test_get_current_user_success_and_errors():
    token, jti = create_access_token({"id": "u1"})
    credentials = SimpleNamespace(credentials=token)
    current = user(id="u1", role=Role.MEDICAL_OFFICER, isActive=True)
    db = FakeDb(get_map={(User, "u1"): current})
    redis = FakeRedis()
    assert await deps.get_current_user(credentials, db, redis) is current

    with pytest.raises(AppError) as no_creds:
        await deps.get_current_user(None, db, redis)
    assert no_creds.value.code == "UNAUTHORIZED"

    redis.store[RedisKeys.jwt_blocklist(jti)] = "1"
    with pytest.raises(AppError) as revoked:
        await deps.get_current_user(credentials, db, redis)
    assert revoked.value.code == "TOKEN_REVOKED"

    bad_token = SimpleNamespace(credentials="bad")
    with pytest.raises(AppError) as invalid:
        await deps.get_current_user(bad_token, db, FakeRedis())
    assert invalid.value.code == "INVALID_TOKEN"

    inactive_db = FakeDb(get_map={(User, "u1"): user(id="u1", isActive=False)})
    with pytest.raises(AppError) as inactive:
        await deps.get_current_user(credentials, inactive_db, FakeRedis())
    assert inactive.value.code == "ACCOUNT_INACTIVE"


@pytest.mark.asyncio
async def test_require_roles_audit_and_mobile_lookup():
    allowed = deps.require_roles(Role.MEDICAL_OFFICER)
    assert await allowed(user(role=Role.MEDICAL_OFFICER))
    with pytest.raises(AppError):
        await allowed(user(role=Role.STATE_ADMIN))

    db = FakeDb(execute_results=[ScalarResult(user(id="found"))])
    assert (await deps.get_user_by_mobile_hash(db, "hash")).id == "found"
    audit_db = FakeDb()
    await deps.audit_log(audit_db, user(id="u1"), "ACTION", "Entity", "e1", {"ok": True})
    assert audit_db.added[0].metadata_ == {"ok": True}

