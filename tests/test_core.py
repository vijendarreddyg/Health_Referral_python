import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from app.core import redis as redis_core
from app.core.errors import (
    AppError,
    conflict,
    forbidden,
    install_error_handlers,
    not_found,
    too_many_requests,
    unauthorized,
    unprocessable,
)
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_mobile,
    mask_mobile,
    mobile_last_four,
    normalize_mobile,
)


def test_error_helpers_and_handlers():
    app = FastAPI()
    install_error_handlers(app)

    @app.get("/app-error")
    async def app_error():
        raise AppError("broken", "BROKEN", 418, {"x": 1})

    @app.get("/validation-error")
    async def validation_error():
        raise RequestValidationError([])

    client = TestClient(app)
    assert client.get("/app-error").status_code == 418
    assert client.get("/app-error").json()["error"]["data"] == {"x": 1}
    assert client.get("/validation-error").status_code == 400
    assert not_found("missing", "MISS").http_status == 404
    assert unauthorized().http_status == 401
    assert forbidden().http_status == 403
    assert conflict("dupe", "DUPE").http_status == 409
    assert unprocessable("bad", "BAD").http_status == 422
    assert too_many_requests("slow", "SLOW").http_status == 429


def test_security_mobile_and_jwt_helpers():
    assert normalize_mobile("+91 98765-43210") == "9876543210"
    assert mask_mobile("9876543210") == "XXXXXX3210"
    assert mobile_last_four("919876543210") == "3210"
    assert len(hash_mobile("9876543210")) == 64
    token, jti = create_access_token({"id": "u1"})
    payload = decode_access_token(token)
    assert payload["id"] == "u1"
    assert payload["jti"] == jti
    with pytest.raises(AppError) as exc:
        decode_access_token("not-a-token")
    assert exc.value.code == "INVALID_TOKEN"


@pytest.mark.asyncio
async def test_redis_keys_and_memory_cache(monkeypatch):
    class BrokenRedis:
        async def get(self, _key):
            raise RuntimeError("offline")

        async def setex(self, *_args):
            raise RuntimeError("offline")

    monkeypatch.setattr(redis_core, "get_redis", lambda: BrokenRedis())
    assert redis_core.RedisKeys.otp("h") == "otp:h"
    assert redis_core.RedisKeys.otp_limit("h") == "otp_limit:h"
    assert redis_core.RedisKeys.jwt_blocklist("j") == "jwt_blocklist:j"
    assert redis_core.RedisKeys.analytics_cache("x") == "analytics:x"
    await redis_core.cache_set_json("k", 60, {"a": 1})
    assert await redis_core.cache_get_json("k") == {"a": 1}

