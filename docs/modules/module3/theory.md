# Module 3: Caching & Performance Optimization

## 🎯 Learning Objectives

By the end of this module, you will:

- Understand caching strategies and their trade-offs
- Implement decorators for cross-cutting concerns
- Use context managers for resource management
- Apply descriptors for computed properties
- Optimize system performance
- Implement rate limiting and throttling
- Understand cache invalidation patterns

## 📦 Real-World Example: Social Media Feed

We'll build a Twitter-like feed system that handles millions of requests.

### System Requirements

Our feed system needs to:

1. **Display user feeds**: Show posts from followed users
2. **Handle high traffic**: Millions of reads, thousands of writes
3. **Cache aggressively**: Most reads should hit cache
4. **Update in real-time**: New posts appear quickly
5. **Rate limit**: Prevent abuse and overload
6. **Track performance**: Monitor slow operations
7. **Manage resources**: Database connections, cache connections

### Why This Example?

Social media feeds demonstrate:
- Read-heavy workloads (perfect for caching)
- Performance optimization needs
- Resource management challenges
- Real-world scalability patterns

## 🐍 Python Concepts

### 1. Decorators

Decorators wrap functions to add functionality without modifying the original code.

#### Basic Decorator

```python
from functools import wraps
from time import time

def timing_decorator(func):
    """Measure and print execution time."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time()
        result = func(*args, **kwargs)
        end = time()
        print(f"{func.__name__} took {end - start:.4f} seconds")
        return result
    return wrapper

@timing_decorator
def slow_function():
    import time
    time.sleep(1)
    return "Done"

# Equivalent to: slow_function = timing_decorator(slow_function)
```

#### Caching Decorator

```python
from functools import wraps
from typing import Any, Callable

def simple_cache(func: Callable) -> Callable:
    """Simple memoization cache."""
    cache = {}
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Create cache key from arguments
        key = str(args) + str(kwargs)
        
        if key not in cache:
            cache[key] = func(*args, **kwargs)
        
        return cache[key]
    
    return wrapper

@simple_cache
def fibonacci(n: int) -> int:
    """Calculate fibonacci with caching."""
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
```

#### Decorator with Parameters

```python
from functools import wraps
from time import time

def cache_with_ttl(ttl_seconds: int):
    """Cache with time-to-live."""
    def decorator(func):
        cache = {}
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = str(args) + str(kwargs)
            now = time()
            
            # Check if cached and not expired
            if key in cache:
                result, timestamp = cache[key]
                if now - timestamp < ttl_seconds:
                    return result
            
            # Compute and cache
            result = func(*args, **kwargs)
            cache[key] = (result, now)
            return result
        
        return wrapper
    return decorator

@cache_with_ttl(ttl_seconds=60)
def get_user_feed(user_id: int):
    """Get feed, cached for 60 seconds."""
    # Expensive operation
    return fetch_from_database(user_id)
```

#### Method Decorators

```python
class FeedService:
    """Service with cached methods."""
    
    @staticmethod
    @cache_with_ttl(30)
    def get_trending_topics():
        """Get trending topics, cached."""
        return expensive_computation()
    
    @simple_cache
    def get_user_posts(self, user_id: int):
        """Get user posts, cached."""
        return self.db.query(user_id)
```

### 2. Context Managers

Context managers ensure proper resource management using `with` statements.

#### Basic Context Manager

```python
class DatabaseConnection:
    """Context manager for database connections."""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.connection = None
    
    def __enter__(self):
        """Called when entering 'with' block."""
        print("Opening connection")
        self.connection = open_connection(self.connection_string)
        return self.connection
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Called when exiting 'with' block."""
        print("Closing connection")
        if self.connection:
            self.connection.close()
        # Return False to propagate exceptions
        return False

# Usage
with DatabaseConnection("postgresql://...") as conn:
    conn.execute("SELECT * FROM posts")
# Connection automatically closed
```

#### Context Manager with contextlib

```python
from contextlib import contextmanager

@contextmanager
def timer(name: str):
    """Context manager to time code blocks."""
    from time import time
    start = time()
    try:
        yield
    finally:
        end = time()
        print(f"{name} took {end - start:.4f} seconds")

# Usage
with timer("Feed loading"):
    load_user_feed()
```

#### Transaction Context Manager

```python
from contextlib import contextmanager

class Database:
    """Database with transaction support."""
    
    @contextmanager
    def transaction(self):
        """Context manager for transactions."""
        self.begin_transaction()
        try:
            yield self
            self.commit()
        except Exception as e:
            self.rollback()
            raise

# Usage
db = Database()
with db.transaction():
    db.insert_post(...)
    db.update_user(...)
# Automatically commits or rolls back
```

### 3. Descriptors

Descriptors control attribute access, enabling computed properties and validation.

#### Basic Descriptor

```python
class CachedProperty:
    """Descriptor that caches the computed value."""
    
    def __init__(self, func):
        self.func = func
        self.name = func.__name__
    
    def __get__(self, obj, objtype=None):
        """Called when accessing the attribute."""
        if obj is None:
            return self
        
        # Check if value is cached
        cache_attr = f'_cached_{self.name}'
        if not hasattr(obj, cache_attr):
            # Compute and cache
            value = self.func(obj)
            setattr(obj, cache_attr, value)
        
        return getattr(obj, cache_attr)

class User:
    """User with cached properties."""
    
    def __init__(self, user_id: int):
        self.user_id = user_id
    
    @CachedProperty
    def follower_count(self):
        """Expensive computation, cached."""
        print("Computing follower count...")
        return count_followers(self.user_id)

# Usage
user = User(123)
count1 = user.follower_count  # Computes
count2 = user.follower_count  # Returns cached value
```

#### Validation Descriptor

```python
class PositiveInteger:
    """Descriptor that validates positive integers."""
    
    def __init__(self, name: str):
        self.name = name
        self.private_name = f'_{name}'
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.private_name)
    
    def __set__(self, obj, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"{self.name} must be a positive integer")
        setattr(obj, self.private_name, value)

class Post:
    """Post with validated attributes."""
    likes = PositiveInteger('likes')
    
    def __init__(self, likes: int):
        self.likes = likes  # Validated!
```

### 4. Performance Profiling

```python
import cProfile
import pstats
from functools import wraps

def profile(func):
    """Decorator to profile function performance."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        
        result = func(*args, **kwargs)
        
        profiler.disable()
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(10)  # Top 10 functions
        
        return result
    return wrapper

@profile
def load_feed():
    """Profile this function."""
    # ... implementation
    pass
```

## 🏗️ System Design Concepts

### Caching Strategies

#### 1. **Cache-Aside (Lazy Loading)**

```python
class FeedService:
    """Service with cache-aside pattern."""
    
    def __init__(self, cache, database):
        self.cache = cache
        self.db = database
    
    def get_user_feed(self, user_id: int):
        """Get feed with cache-aside."""
        cache_key = f"feed:{user_id}"
        
        # Try cache first
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        
        # Cache miss - load from database
        feed = self.db.get_feed(user_id)
        
        # Store in cache
        self.cache.set(cache_key, feed, ttl=300)
        
        return feed
```

#### 2. **Write-Through Cache**

```python
class PostService:
    """Service with write-through cache."""
    
    def create_post(self, post):
        """Create post and immediately cache."""
        # Write to database
        self.db.save(post)
        
        # Write to cache
        cache_key = f"post:{post.id}"
        self.cache.set(cache_key, post, ttl=3600)
        
        # Also invalidate affected feeds
        self._invalidate_follower_feeds(post.user_id)
```

#### 3. **Write-Behind (Write-Back) Cache**

```python
from queue import Queue
from threading import Thread

class WriteBackCache:
    """Cache that writes to DB asynchronously."""
    
    def __init__(self, database):
        self.cache = {}
        self.db = database
        self.write_queue = Queue()
        self._start_writer_thread()
    
    def set(self, key, value):
        """Set in cache and queue for DB write."""
        self.cache[key] = value
        self.write_queue.put((key, value))
    
    def get(self, key):
        """Get from cache."""
        return self.cache.get(key)
    
    def _start_writer_thread(self):
        """Background thread to write to DB."""
        def writer():
            while True:
                key, value = self.write_queue.get()
                self.db.write(key, value)
        
        thread = Thread(target=writer, daemon=True)
        thread.start()
```

### Cache Invalidation Patterns

```python
from enum import Enum
from typing import Set

class InvalidationStrategy(Enum):
    """Cache invalidation strategies."""
    TIME_BASED = "time"  # TTL
    EVENT_BASED = "event"  # On updates
    MANUAL = "manual"  # Explicit calls

class SmartCache:
    """Cache with multiple invalidation strategies."""
    
    def __init__(self):
        self.cache = {}
        self.dependencies = {}  # Track dependencies
    
    def set(self, key: str, value, ttl: int = None):
        """Set value with optional TTL."""
        from time import time
        expiry = (time() + ttl) if ttl else None
        self.cache[key] = (value, expiry)
    
    def get(self, key: str):
        """Get value if not expired."""
        from time import time
        if key not in self.cache:
            return None
        
        value, expiry = self.cache[key]
        if expiry and time() > expiry:
            del self.cache[key]
            return None
        
        return value
    
    def invalidate(self, key: str):
        """Manually invalidate a key."""
        if key in self.cache:
            del self.cache[key]
    
    def invalidate_pattern(self, pattern: str):
        """Invalidate keys matching pattern."""
        import re
        regex = re.compile(pattern)
        keys_to_delete = [
            key for key in self.cache.keys()
            if regex.match(key)
        ]
        for key in keys_to_delete:
            del self.cache[key]
    
    def add_dependency(self, key: str, depends_on: str):
        """Mark that key depends on another key."""
        if depends_on not in self.dependencies:
            self.dependencies[depends_on] = set()
        self.dependencies[depends_on].add(key)
    
    def invalidate_cascade(self, key: str):
        """Invalidate key and all dependent keys."""
        self.invalidate(key)
        
        # Invalidate dependents
        if key in self.dependencies:
            for dependent in self.dependencies[key]:
                self.invalidate_cascade(dependent)
```

### Rate Limiting Patterns

#### Token Bucket Algorithm

```python
from time import time
from dataclasses import dataclass

@dataclass
class TokenBucket:
    """Token bucket rate limiter."""
    capacity: int  # Maximum tokens
    refill_rate: float  # Tokens per second
    
    def __post_init__(self):
        self.tokens = self.capacity
        self.last_refill = time()
    
    def _refill(self):
        """Refill tokens based on time elapsed."""
        now = time()
        elapsed = now - self.last_refill
        tokens_to_add = elapsed * self.refill_rate
        
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill = now
    
    def consume(self, tokens: int = 1) -> bool:
        """Try to consume tokens. Returns True if allowed."""
        self._refill()
        
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        
        return False

# Usage
limiter = TokenBucket(capacity=10, refill_rate=1.0)  # 10 max, 1/sec

for i in range(15):
    if limiter.consume():
        print(f"Request {i+1}: Allowed")
    else:
        print(f"Request {i+1}: Rate limited")
```

#### Decorator for Rate Limiting

```python
from functools import wraps

def rate_limit(max_calls: int, period: int):
    """Decorator for rate limiting."""
    def decorator(func):
        limiter = TokenBucket(
            capacity=max_calls,
            refill_rate=max_calls / period
        )
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not limiter.consume():
                raise RateLimitError("Too many requests")
            return func(*args, **kwargs)
        
        return wrapper
    return decorator

@rate_limit(max_calls=100, period=60)
def api_endpoint():
    """Limited to 100 calls per minute."""
    return "Success"
```

## 💡 Design Trade-offs

### Caching Trade-offs

| Strategy | Pros | Cons | Use Case |
|----------|------|------|----------|
| **Cache-Aside** | Simple, flexible | Cache misses slow | Read-heavy |
| **Write-Through** | Always consistent | Slower writes | Consistency critical |
| **Write-Behind** | Fast writes | Can lose data | High write throughput |
| **Refresh-Ahead** | Fast reads | Complex, can waste resources | Predictable access |

### Cache Eviction Policies

```python
from collections import OrderedDict

class LRUCache:
    """Least Recently Used cache."""
    
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity
    
    def get(self, key):
        """Get item and mark as recently used."""
        if key not in self.cache:
            return None
        
        # Move to end (most recent)
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def set(self, key, value):
        """Set item, evict LRU if necessary."""
        if key in self.cache:
            self.cache.move_to_end(key)
        
        self.cache[key] = value
        
        if len(self.cache) > self.capacity:
            # Remove least recently used (first item)
            self.cache.popitem(last=False)
```

## 🎯 Real-World Architecture

Complete feed system with caching:

```python
from contextlib import contextmanager
from functools import wraps
from typing import List, Optional
import time

class CacheManager:
    """Manages caching with multiple strategies."""
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.local_cache = LRUCache(capacity=1000)
    
    def get(self, key: str) -> Optional[any]:
        """Two-level cache: local then Redis."""
        # Try local cache first
        value = self.local_cache.get(key)
        if value is not None:
            return value
        
        # Try Redis
        value = self.redis.get(key)
        if value is not None:
            # Populate local cache
            self.local_cache.set(key, value)
        
        return value
    
    def set(self, key: str, value: any, ttl: int = 300):
        """Set in both caches."""
        self.local_cache.set(key, value)
        self.redis.setex(key, ttl, value)
    
    def invalidate(self, key: str):
        """Invalidate from both caches."""
        self.local_cache.cache.pop(key, None)
        self.redis.delete(key)

class FeedService:
    """Complete feed service with caching and rate limiting."""
    
    def __init__(self, db, cache_manager):
        self.db = db
        self.cache = cache_manager
        self.rate_limiters = {}
    
    @rate_limit(max_calls=1000, period=60)
    def get_user_feed(self, user_id: int) -> List[dict]:
        """Get user feed with caching."""
        cache_key = f"feed:{user_id}"
        
        # Try cache
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        # Load from database
        with self._db_timer("get_user_feed"):
            feed = self.db.fetch_feed(user_id)
        
        # Cache result
        self.cache.set(cache_key, feed, ttl=300)
        
        return feed
    
    def create_post(self, user_id: int, content: str):
        """Create post and invalidate affected caches."""
        # Create post
        post = self.db.create_post(user_id, content)
        
        # Invalidate user's feed
        self.cache.invalidate(f"feed:{user_id}")
        
        # Invalidate followers' feeds
        followers = self.db.get_followers(user_id)
        for follower_id in followers:
            self.cache.invalidate(f"feed:{follower_id}")
        
        return post
    
    @contextmanager
    def _db_timer(self, operation: str):
        """Context manager for timing DB operations."""
        start = time.time()
        try:
            yield
        finally:
            duration = time.time() - start
            if duration > 1.0:  # Log slow queries
                print(f"SLOW: {operation} took {duration:.2f}s")
```

## 🔧 Production Libraries vs. Our Implementation

### Caching Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[cachetools](https://github.com/tkem/cachetools)** | LRU, TTL, LFU caches | In-memory caching with eviction policies |
| **[functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)** | LRU decorator | Built-in, simple function memoization |
| **[redis-py](https://github.com/redis/redis-py)** | Distributed cache | Multi-server, persistence, pub/sub |
| **[diskcache](http://www.grantjenks.com/docs/diskcache/)** | Disk-based cache | Large datasets, persistence |
| **[aiocache](https://github.com/aio-libs/aiocache)** | Async caching | Async applications |

### Rate Limiting Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[slowapi](https://github.com/laurentS/slowapi)** | Rate limiting for FastAPI/Flask | Web APIs |
| **[ratelimit](https://github.com/tomasbasham/ratelimit)** | Simple decorator-based limiting | Function-level limiting |
| **[pyrate-limiter](https://github.com/vutran1710/PyrateLimiter)** | Advanced algorithms (leaky bucket, etc.) | Complex rate limiting needs |

### What These Libraries Abstract Away

**cachetools provides:**
```python
from cachetools import TTLCache, cached

# You write:
cache = TTLCache(maxsize=100, ttl=300)

@cached(cache)
def expensive_function(x):
    return x * x

# Library handles:
# - Thread-safe operations
# - Multiple eviction policies (LRU, LFU, TTL, RR)
# - Size management
# - TTL expiration
# - Cache statistics
# - Typed decorators
```

**redis-py provides:**
```python
import redis
from redis import Redis

# You write:
r = Redis(host='localhost', port=6379)
r.setex('key', 300, 'value')  # TTL: 300 seconds
value = r.get('key')

# Library handles:
# - Connection pooling
# - Serialization/deserialization
# - Retry logic
# - Cluster support
# - Pub/sub messaging
# - Transactions (MULTI/EXEC)
# - Lua scripting
# - Pipeline batching
```

**slowapi provides:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

# You write:
limiter = Limiter(key_func=get_remote_address)

@app.get("/api/data")
@limiter.limit("5/minute")
async def get_data():
    return {"data": "..."}

# Library handles:
# - Rate limit algorithms
# - Storage backends (memory/Redis)
# - Per-user/IP limiting
# - Custom key functions
# - Limit headers (X-RateLimit-*)
# - 429 responses
# - Distributed rate limiting
```

### Context Manager Libraries

| Library | What It Provides |
|---------|-----------------|
| **[contextlib](https://docs.python.org/3/library/contextlib.html)** | Built-in utilities (@contextmanager, ExitStack) |
| **[contextlib2](https://contextlib2.readthedocs.io/)** | Backports and additional utilities |

### Performance Profiling Tools

| Tool | Purpose |
|------|---------|
| **[py-spy](https://github.com/benfred/py-spy)** | Sampling profiler, no code changes |
| **[line_profiler](https://github.com/pyutils/line_profiler)** | Line-by-line profiling |
| **[memory_profiler](https://github.com/pythonprofilers/memory_profiler)** | Memory usage profiling |
| **[Pyroscope](https://pyroscope.io/)** | Continuous profiling platform |

### When to Build vs. Use a Library

**Build your own when:**
- ✅ Learning caching fundamentals
- ✅ Extremely simple use case
- ✅ Custom eviction logic needed
- ✅ Academic/educational purposes

**Use a library when:**
- ✅ Production systems
- ✅ Distributed caching needed
- ✅ Complex rate limiting rules
- ✅ Need monitoring/metrics
- ✅ Multiple cache backends
- ✅ Time-sensitive delivery

### Library Comparison Example

```python
# Our implementation (~100 lines):
def cache_with_ttl(ttl_seconds):
    def decorator(func):
        cache = {}
        @wraps(func)
        def wrapper(*args):
            # ... manual TTL checking, cleanup, etc.
            pass
        return wrapper
    return decorator

# Using cachetools (~3 lines):
from cachetools import TTLCache, cached

@cached(cache=TTLCache(maxsize=128, ttl=60))
def my_function(x):
    return expensive_computation(x)

# Bonus: Thread-safe, tested, optimized, maintained!
```

## 📚 Key Takeaways

1. **Cache aggressively**: But understand invalidation
2. **Use decorators**: For cross-cutting concerns
3. **Context managers**: Ensure resource cleanup
4. **Descriptors**: For computed properties
5. **Profile first**: Optimize bottlenecks, not guesses
6. **Rate limit**: Protect your system
7. **Leverage mature libraries**: Focus on business logic, not infrastructure

## 🚀 Next Steps

Ready to optimize? Head to the [exercises](exercises.md) to build a high-performance feed system!

---

!!! quote "Performance Principle"
    "Premature optimization is the root of all evil. But knowing where to optimize is the root of all good performance." - Adapted from Donald Knuth

