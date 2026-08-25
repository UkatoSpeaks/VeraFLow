from app.storage.context_store import ContextStore


def test_first_context_is_accepted():
    store = ContextStore()

    accepted, context = store.upsert(
        scope="merchant",
        context_id="m_001",
        version=1,
        payload={"name": "Dr. Meera"},
        delivered_at="2026-08-25T10:00:00Z",
    )

    assert accepted is True
    assert context.version == 1
    assert context.payload["name"] == "Dr. Meera"


def test_same_version_is_noop():
    store = ContextStore()

    store.upsert(
        scope="merchant",
        context_id="m_001",
        version=1,
        payload={"name": "Dr. Meera"},
        delivered_at="2026-08-25T10:00:00Z",
    )

    accepted, context = store.upsert(
        scope="merchant",
        context_id="m_001",
        version=1,
        payload={"name": "Changed Name"},
        delivered_at="2026-08-25T11:00:00Z",
    )

    assert accepted is False
    assert context.version == 1
    assert context.payload["name"] == "Dr. Meera"


def test_older_version_is_ignored():
    store = ContextStore()

    store.upsert(
        scope="merchant",
        context_id="m_001",
        version=3,
        payload={"sales": 100},
        delivered_at="2026-08-25T12:00:00Z",
    )

    accepted, context = store.upsert(
        scope="merchant",
        context_id="m_001",
        version=2,
        payload={"sales": 50},
        delivered_at="2026-08-25T11:00:00Z",
    )

    assert accepted is False
    assert context.version == 3
    assert context.payload["sales"] == 100


def test_newer_version_replaces_old_version():
    store = ContextStore()

    store.upsert(
        scope="merchant",
        context_id="m_001",
        version=1,
        payload={"sales": 100},
        delivered_at="2026-08-25T10:00:00Z",
    )

    accepted, context = store.upsert(
        scope="merchant",
        context_id="m_001",
        version=2,
        payload={"sales": 150},
        delivered_at="2026-08-25T11:00:00Z",
    )

    assert accepted is True
    assert context.version == 2
    assert context.payload["sales"] == 150


def test_different_scopes_are_independent():
    store = ContextStore()

    store.upsert(
        scope="merchant",
        context_id="m_001",
        version=1,
        payload={"name": "Merchant"},
        delivered_at="2026-08-25T10:00:00Z",
    )

    store.upsert(
        scope="customer",
        context_id="m_001",
        version=1,
        payload={"name": "Customer"},
        delivered_at="2026-08-25T10:00:00Z",
    )

    merchant = store.get(
        scope="merchant",
        context_id="m_001",
    )

    customer = store.get(
        scope="customer",
        context_id="m_001",
    )

    assert merchant is not None
    assert customer is not None

    assert merchant.payload["name"] == "Merchant"
    assert customer.payload["name"] == "Customer"