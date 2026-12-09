class RotatingKeyPool:
    def __init__(self, keys: list[str]) -> None:
        self._keys = list(keys)
        self._cooldowns: dict[str, float] = {}

    def acquire(self) -> str:
        pass

    def mark_rate_limited(self, key: str, retry_after_seconds: float) -> None:
        pass
