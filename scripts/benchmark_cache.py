import asyncio
import time
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from main import AsyncLruCache


async def run_cache_benchmark(iterations: int = 5000):
    cache = AsyncLruCache(maxsize=256, ttl_seconds=600)

    start_set = time.perf_counter()
    for idx in range(iterations):
        await cache.set(f"key-{idx % 300}", {"value": idx})
    set_time = time.perf_counter() - start_set

    start_get = time.perf_counter()
    hits = 0
    for idx in range(iterations):
        value = await cache.get(f"key-{idx % 300}")
        if value is not None:
            hits += 1
    get_time = time.perf_counter() - start_get

    print(f"iterations={iterations}")
    print(f"set_ops_per_sec={iterations / set_time:.2f}")
    print(f"get_ops_per_sec={iterations / get_time:.2f}")
    print(f"hit_ratio={hits / iterations:.2%}")


if __name__ == "__main__":
    asyncio.run(run_cache_benchmark())
