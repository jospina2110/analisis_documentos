from app.schemas.document import DocumentQueryResponse


class ResponseCache:
    _instance: "ResponseCache | None" = None

    def __new__(cls) -> "ResponseCache":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._cache = {}
        return cls._instance

    def get(self, key: str) -> DocumentQueryResponse | None:
        return self._cache.get(key)

    def set(self, key: str, value: DocumentQueryResponse) -> None:
        self._cache[key] = value


response_cache = ResponseCache()
