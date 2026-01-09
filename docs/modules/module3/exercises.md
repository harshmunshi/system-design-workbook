# Module 3: Exercises

Build a high-performance social media feed system with caching and optimization!

## 🎯 Exercise Overview

Progressive exercises to build a scalable feed system:

1. **Exercise 1**: Caching decorators
2. **Exercise 2**: Context managers for resources
3. **Exercise 3**: Performance optimization with descriptors
4. **Exercise 4**: Complete feed system with multi-level caching

## 📁 Setup

```bash
cd exercises/module3
```

## Exercise 1: Caching Decorators

**File**: `exercises/module3/exercise1.py`

### Requirements

Implement various caching decorators:

1. **@simple_cache**
   - Basic memoization
   - Cache function results based on arguments
   - No expiration

2. **@cache_with_ttl(seconds)**
   - Cache with time-to-live
   - Expire entries after TTL
   - Track timestamps

3. **@cache_with_max_size(size)**
   - LRU cache with max size
   - Evict least recently used when full
   - Track access order

4. **@timing_decorator**
   - Measure function execution time
   - Log slow operations (> 100ms)
   - Return timing info

### Example Usage

```python
@simple_cache
def expensive_computation(n: int) -> int:
    """Cached indefinitely."""
    time.sleep(1)
    return n * n

@cache_with_ttl(60)
def get_trending_topics() -> List[str]:
    """Cached for 60 seconds."""
    return fetch_from_api()

@cache_with_max_size(100)
def get_user_profile(user_id: int) -> dict:
    """LRU cache, max 100 entries."""
    return load_from_db(user_id)

@timing_decorator
def process_feed():
    """Automatically timed."""
    # ... processing
    pass
```

---

## Exercise 2: Resource Management with Context Managers

**File**: `exercises/module3/exercise2.py`

### Requirements

Implement context managers for resource management:

1. **DatabaseConnection**
   - Context manager for DB connections
   - Auto-open on enter, auto-close on exit
   - Handle exceptions properly

2. **@timer(name)** context manager
   - Time code blocks
   - Print elapsed time
   - Use as context manager: `with timer("operation"):`

3. **CacheTransaction**
   - Batch cache operations
   - Commit all at once on success
   - Rollback on failure

4. **connection_pool** context manager
   - Manage pool of connections
   - Check out connection on enter
   - Return to pool on exit
   - Handle max connections

### Example Usage

```python
# Database connection
with DatabaseConnection("postgresql://...") as conn:
    conn.execute("SELECT * FROM posts")
# Auto-closed

# Timing
with timer("Feed loading"):
    load_feed()
    process_posts()
# Prints: "Feed loading took 0.1234 seconds"

# Cache transaction
with CacheTransaction(cache) as txn:
    txn.set("key1", "value1")
    txn.set("key2", "value2")
    # Both committed together

# Connection pool
with connection_pool.get_connection() as conn:
    conn.query("...")
# Returned to pool
```

---

## Exercise 3: Computed Properties with Descriptors

**File**: `exercises/module3/exercise3.py`

### Requirements

Implement descriptors for computed and cached properties:

1. **CachedProperty**
   - Compute value once
   - Cache on first access
   - Reuse cached value

2. **ValidatedProperty**
   - Validate on set
   - Custom validation function
   - Clear error messages

3. **LazyProperty**
   - Lazy loading
   - Compute only when accessed
   - Support invalidation

4. **User** and **Post** classes using descriptors
   - User: follower_count, engagement_rate
   - Post: like_count, is_trending

### Example Usage

```python
class User:
    def __init__(self, user_id: int):
        self.user_id = user_id
        self._followers = None
    
    @CachedProperty
    def follower_count(self) -> int:
        """Expensive query, cached."""
        print("Computing follower count...")
        return count_followers(self.user_id)
    
    @CachedProperty
    def engagement_rate(self) -> float:
        """Computed and cached."""
        return self.total_interactions / self.follower_count

# Usage
user = User(123)
count1 = user.follower_count  # Computes
count2 = user.follower_count  # Returns cached
```

---

## Exercise 4: Complete Feed System

**File**: `exercises/module3/exercise4.py`

### Requirements

Build a complete high-performance feed system:

1. **LRUCache** class
   - Least Recently Used eviction
   - O(1) get and set
   - Track access order

2. **MultiLevelCache**
   - L1: In-memory (fast, small)
   - L2: Redis-like (medium, larger)
   - L3: Database (slow, complete)
   - Populate upper levels on cache miss

3. **RateLimiter** using Token Bucket
   - Configurable rate and burst
   - Per-user rate limiting
   - Return retry-after on limit

4. **FeedService** class
   - `get_user_feed(user_id)` with multi-level caching
   - `create_post(user_id, content)` with cache invalidation
   - `get_trending()` with aggressive caching
   - All methods rate-limited
   - All methods timed

5. **Performance monitoring**
   - Track cache hit rates
   - Log slow operations
   - Metrics for optimization

### Architecture

```python
class FeedService:
    """High-performance feed service."""
    
    def __init__(
        self,
        database,
        cache: MultiLevelCache,
        rate_limiter: RateLimiter
    ):
        self.db = database
        self.cache = cache
        self.limiter = rate_limiter
        self.metrics = PerformanceMetrics()
    
    @timing_decorator
    @rate_limit(max_calls=100, period=60)
    def get_user_feed(self, user_id: int) -> List[Post]:
        """
        Get feed with multi-level caching.
        
        Cache strategy:
        - L1 (memory): 1000 feeds, 1 minute TTL
        - L2 (Redis): 10000 feeds, 5 minute TTL
        - L3 (DB): All feeds
        """
        pass
    
    def create_post(self, user_id: int, content: str) -> Post:
        """
        Create post and invalidate caches.
        
        Invalidation strategy:
        - Author's feed
        - All followers' feeds
        - Trending cache if applicable
        """
        pass
    
    @cache_with_ttl(30)
    def get_trending(self) -> List[Post]:
        """Get trending posts, aggressively cached."""
        pass
    
    def get_performance_report(self) -> dict:
        """Get performance metrics."""
        return {
            "cache_hit_rate": self.metrics.hit_rate(),
            "avg_response_time": self.metrics.avg_time(),
            "slow_queries": self.metrics.slow_queries(),
        }
```

### Business Logic

- Feed includes posts from followed users
- Posts sorted by timestamp (newest first)
- Trending based on engagement score
- Rate limit: 100 requests per minute per user
- Cache feeds for 5 minutes
- Cache trending for 30 seconds

### Example Usage

```python
# Initialize components
db = Database()
cache = MultiLevelCache(
    l1_size=1000,
    l1_ttl=60,
    l2_size=10000,
    l2_ttl=300
)
limiter = RateLimiter(max_requests=100, window=60)

# Create service
service = FeedService(db, cache, limiter)

# Get feed (cached)
feed = service.get_user_feed(user_id=123)
print(f"Feed has {len(feed)} posts")

# Create post (invalidates caches)
post = service.create_post(
    user_id=123,
    content="Hello, world!"
)

# Get trending (aggressively cached)
trending = service.get_trending()

# Performance report
report = service.get_performance_report()
print(f"Cache hit rate: {report['cache_hit_rate']:.2%}")
print(f"Avg response time: {report['avg_response_time']:.3f}s")
```

---

## 🎯 Challenge Extensions

### Challenge 1: Cache Warming
Pre-populate cache with popular data:
- Background job to warm cache
- Predict what users will request
- Minimize cold starts

### Challenge 2: Distributed Caching
Extend to distributed system:
- Cache sharding by key
- Consistent hashing
- Cache replication

### Challenge 3: Smart Cache Invalidation
Implement intelligent invalidation:
- Track dependencies between cache entries
- Cascade invalidation
- Partial invalidation for efficiency

### Challenge 4: Adaptive TTL
Dynamic TTL based on access patterns:
- Longer TTL for frequently accessed
- Shorter TTL for rarely accessed
- Learn from usage patterns

### Challenge 5: Query Batching
Batch multiple cache requests:
- Reduce network round trips
- Batch similar queries
- Pipeline Redis operations

## ✅ Checklist

Before moving to the next module:

- [ ] Implement decorators with and without parameters
- [ ] Create context managers using both methods
- [ ] Use descriptors for computed properties
- [ ] Implement LRU cache correctly
- [ ] Handle cache invalidation properly
- [ ] Implement token bucket rate limiting
- [ ] Track performance metrics
- [ ] Optimize based on profiling
- [ ] Understand caching trade-offs

## 🚀 Next Module

Ready for databases? Move on to [Module 4: Database Design & Persistence](../module4/theory.md)!

---

!!! tip "Performance Testing"
    Use the timing decorator extensively. Profile before and after optimizations to measure real improvements!

