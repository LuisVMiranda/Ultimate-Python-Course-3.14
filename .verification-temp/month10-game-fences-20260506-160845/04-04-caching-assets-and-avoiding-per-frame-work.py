from collections import OrderedDict
from dataclasses import dataclass


@dataclass(frozen=True)
class PreparedAsset:
    name: str
    bytes_loaded: int


class AssetCache:
    def __init__(self, max_items: int = 4) -> None:
        if max_items <= 0:
            raise ValueError("max_items must be positive")
        self._max_items = max_items
        self._items: OrderedDict[str, PreparedAsset] = OrderedDict()

    def get(self, name: str, loader) -> PreparedAsset:
        if not name or "/" in name or "\\" in name:
            raise ValueError("asset names must be simple local keys")
        if name in self._items:
            asset = self._items.pop(name)
            self._items[name] = asset
            return asset

        asset = loader(name)
        self._items[name] = asset
        while len(self._items) > self._max_items:
            self._items.popitem(last=False)
        return asset

    def keys(self) -> tuple[str, ...]:
        return tuple(self._items.keys())


def fake_loader_factory():
    calls: list[str] = []

    def load(name: str) -> PreparedAsset:
        calls.append(name)
        return PreparedAsset(name=name, bytes_loaded=len(name) * 100)

    return load, calls


if __name__ == "__main__":
    cache = AssetCache(max_items=2)
    loader, calls = fake_loader_factory()
    cache.get("player", loader)
    cache.get("coin", loader)
    cache.get("player", loader)
    cache.get("enemy", loader)
    print(f"loaded: {calls}")
    print(f"cached keys: {cache.keys()}")
