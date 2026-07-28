from types import SimpleNamespace


class ScalarResult:
    def __init__(self, value=None, values=None):
        self.value = value
        self.values = values if values is not None else ([] if value is None else [value])

    def scalar_one(self):
        return self.value

    def scalar_one_or_none(self):
        return self.value

    def scalars(self):
        return self

    def unique(self):
        return self

    def __iter__(self):
        return iter(self.values)


class FakeDb:
    def __init__(self, *, get_map=None, execute_results=None):
        self.get_map = get_map or {}
        self.execute_results = list(execute_results or [])
        self.added = []
        self.committed = False
        self.flushed = False
        self.refreshed = []
        self.deleted = []

    async def get(self, model, key):
        return self.get_map.get((model, key)) or self.get_map.get(key)

    async def execute(self, _stmt):
        if self.execute_results:
            result = self.execute_results.pop(0)
            return result if hasattr(result, "scalar_one") else ScalarResult(result)
        return ScalarResult()

    def add(self, item):
        self.added.append(item)

    async def commit(self):
        self.committed = True

    async def flush(self):
        self.flushed = True
        for index, item in enumerate(self.added, start=1):
            if hasattr(item, "id") and getattr(item, "id", None) is None:
                item.id = f"flushed-{index}"

    async def refresh(self, item):
        self.refreshed.append(item)
        if not getattr(item, "id", None):
            item.id = "generated-id"

    async def delete(self, item):
        self.deleted.append(item)


class FakeRedis:
    def __init__(self):
        self.store = {}
        self.increments = {}
        self.expirations = {}
        self.deleted = []

    async def incr(self, key):
        self.increments[key] = self.increments.get(key, 0) + 1
        return self.increments[key]

    async def expire(self, key, seconds):
        self.expirations[key] = seconds

    async def ttl(self, _key):
        return 123

    async def setex(self, key, seconds, value):
        self.store[key] = value
        self.expirations[key] = seconds

    async def get(self, key):
        return self.store.get(key)

    async def delete(self, *keys):
        self.deleted.extend(keys)
        for key in keys:
            self.store.pop(key, None)

    async def keys(self, _pattern):
        return []


def user(**overrides):
    values = {
        "id": "user-1",
        "name": "Test User",
        "role": None,
        "facilityId": "facility-1",
        "district": "District",
        "isActive": True,
        "facility": None,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def facility(**overrides):
    values = {
        "id": "facility-1",
        "facilityCode": "PHC-001",
        "name": "Facility",
        "nameTe": None,
        "tier": None,
        "district": "District",
        "mandal": "Mandal",
        "address": "Address",
        "lat": 17.0,
        "lng": 78.0,
        "phone": None,
        "emergencyAvailable": False,
        "totalBeds": 10,
        "isActive": True,
        "availability": None,
        "specialties": [],
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def referral(**overrides):
    values = {
        "id": "ref-1",
        "referralCode": "TS-PHC-001-2026-00000001",
        "fromFacilityId": "facility-1",
        "toFacilityId": "facility-2",
        "createdById": "user-1",
        "status": None,
        "urgency": None,
        "chiefComplaint": "Chest pain",
        "reasonForReferral": "Needs care",
        "statusLogs": [],
        "outcome": None,
    }
    values.update(overrides)
    return SimpleNamespace(**values)
