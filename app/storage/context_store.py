from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from threading import RLock
from typing import Any


@dataclass(frozen=True)
class StoredContext:
    scope: str
    context_id: str
    version: int
    payload: dict[str, Any]
    delivered_at: str


class ContextStore:
    """
    In-memory, version-aware context store.

    Context is uniquely identified by:
        scope + context_id

    Version rules:
        - First version is accepted.
        - Higher version replaces the existing context.
        - Same version is a no-op.
        - Lower version is ignored.

    The store is thread-safe because FastAPI may handle
    multiple requests concurrently.
    """

    def __init__(self) -> None:
        self._contexts: dict[tuple[str, str], StoredContext] = {}
        self._lock = RLock()

    def upsert(
        self,
        *,
        scope: str,
        context_id: str,
        version: int,
        payload: dict[str, Any],
        delivered_at: str,
    ) -> tuple[bool, StoredContext]:
        """
        Store a context if it is newer than the currently stored version.

        Returns:
            (accepted, stored_context)

        accepted=True:
            The context was newly stored or replaced.

        accepted=False:
            The incoming version was already stored or is stale.
        """

        key = (scope, context_id)

        with self._lock:
            existing = self._contexts.get(key)

            # First context for this scope/context_id.
            if existing is None:
                stored = StoredContext(
                    scope=scope,
                    context_id=context_id,
                    version=version,
                    payload=deepcopy(payload),
                    delivered_at=delivered_at,
                )

                self._contexts[key] = stored

                return True, stored

            # Ignore duplicate or stale versions.
            if version <= existing.version:
                return False, existing

            # Newer version replaces the old context atomically.
            stored = StoredContext(
                scope=scope,
                context_id=context_id,
                version=version,
                payload=deepcopy(payload),
                delivered_at=delivered_at,
            )

            self._contexts[key] = stored

            return True, stored

    def get(
        self,
        *,
        scope: str,
        context_id: str,
    ) -> StoredContext | None:
        """
        Retrieve the latest context for a scope/context_id pair.
        """

        key = (scope, context_id)

        with self._lock:
            context = self._contexts.get(key)

            if context is None:
                return None

            # Return a copy so callers cannot mutate our internal state.
            return StoredContext(
                scope=context.scope,
                context_id=context.context_id,
                version=context.version,
                payload=deepcopy(context.payload),
                delivered_at=context.delivered_at,
            )

    def exists(
        self,
        *,
        scope: str,
        context_id: str,
    ) -> bool:
        """
        Check whether context exists.
        """

        key = (scope, context_id)

        with self._lock:
            return key in self._contexts

    def delete(
        self,
        *,
        scope: str,
        context_id: str,
    ) -> bool:
        """
        Delete a context.

        Returns True if a context existed and was deleted.
        """

        key = (scope, context_id)

        with self._lock:
            return self._contexts.pop(key, None) is not None

    def clear(self) -> None:
        """
        Clear all stored contexts.

        Useful for tests and local development.
        """

        with self._lock:
            self._contexts.clear()

    def count(self) -> int:
        """
        Return the number of stored contexts.
        """

        with self._lock:
            return len(self._contexts)