# Caching Assets And Avoiding Per-Frame Work

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why repeated loading hurts frame time.
- Build a small bounded cache for local game assets.
- Decide when caching is helpful and when it is risky.
- Avoid doing setup work inside the frame loop.

## 🧠 Layman Explanation

Loading the same image every frame is like walking to the store before every bite of dinner. Put the food on the table once, then use it. Games should load and prepare repeated assets at controlled times, not every frame.

> Key mental model: the frame loop should use prepared work, not redo preparation.

## 🌍 Why This Matters

Assets, fonts, level data, and generated surfaces can be expensive. Even when the beginner project uses placeholders, the habit matters: load once, validate once, convert once, and reuse. Python's `functools.lru_cache()` can cache pure function results, while a custom cache can enforce game-specific limits and names.

| Work Type | Bad Place | Better Place |
|---|---|---|
| Load image | Every draw call | Asset-loading phase |
| Parse level JSON | Every update | Level transition |
| Build font text | Every frame for static labels | When text changes |
| Generate collision grid | Every collision check | After level load |

## 📚 Concept Walkthrough

A cache stores the result of previous work. Use it when the input is stable and repeated. Avoid it when the result depends on changing state, hidden files, or unbounded user input. For local game assets, keep keys explicit and reject unknown names.

## 💻 Code Example

```python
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
```

The fake loader makes the behavior testable without external image files. In a pygame project, the loader might call `pygame.image.load()` and prepare surfaces once before the main loop uses them.

## ⚠️ Common Mistakes

- Loading image or sound files inside `draw()`.
- Caching by raw path strings from untrusted input.
- Letting a cache grow forever.
- Caching changing values that should be recalculated.
- Forgetting to measure whether caching improved the real hotspot.

## 💡 Reminder

Cache repeated stable work, but keep the cache bounded and understandable.

## 🧼 Clean-Code Lens

- Use simple asset keys instead of arbitrary paths.
- Keep loading code at the boundary of the program.
- Keep rendering functions focused on drawing prepared objects.
- Make cache size explicit.
- Add tests for cache hits, misses, and eviction.

## 🧪 Practice Tasks

1. Add a `clear()` method for level transitions.
2. Write a test proving the second `player` request does not call the loader.
3. Add a maximum byte budget in addition to `max_items`.
4. Explain why static HUD text can be cached when it does not change.
5. Sketch how `pygame.Surface.convert()` fits into an asset-preparation phase.

## ✅ Knowledge Check

1. Why is per-frame asset loading harmful?
2. Why does the example reject names containing path separators?
3. What does the cache evict when it exceeds `max_items`?
4. When should cached HUD text be rebuilt?
5. Why should caching be measured after implementation?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  WATCH: repeated disk or preparation cost
END

CHECK 2
BEGIN
  CONSIDER: local keys, path boundary, untrusted input
END

CHECK 3
BEGIN
  LOOK AT: oldest item, OrderedDict order
END

CHECK 4
BEGIN
  TRIGGER: score change, health change, message change
END

CHECK 5
BEGIN
  COMPARE: before timing, after timing, same behavior
END
```

## 🔗 Resources

- [Official Python documentation: functools.lru_cache](https://docs.python.org/3.14/library/functools.html#functools.lru_cache)
- [Official Python documentation: collections.OrderedDict](https://docs.python.org/3.14/library/collections.html#collections.OrderedDict)
- [pygame-ce documentation: Surface.convert](https://pyga.me/docs/ref/surface.html#pygame.Surface.convert)

## 🧭 Takeaways

- Most game loops should use prepared assets instead of preparing assets.
- Bounded caches protect both smoothness and memory.
- Asset cache keys should be explicit, local, and easy to validate.
