# Module 2: Exercises

Build a URL shortener service using Enums, Protocols, and Abstract Base Classes!

## 🎯 Exercise Overview

You'll progressively build a complete URL shortener:

1. **Exercise 1**: Core link model with Enums
2. **Exercise 2**: Storage implementations using Protocols
3. **Exercise 3**: Service layer with dependency injection
4. **Exercise 4**: Complete API with rate limiting and analytics

## 📁 Setup

Navigate to the exercises directory:

```bash
cd exercises/module2
```

## Exercise 1: Link Model with Enums

**File**: `exercises/module2/exercise1.py`

### Requirements

Create the core domain model for shortened links:

1. **LinkStatus** enum
   - ACTIVE
   - EXPIRED
   - DISABLED
   - DELETED

2. **Link** dataclass
   - `code`: str (the short code)
   - `original_url`: str
   - `status`: LinkStatus
   - `created_at`: datetime
   - `expires_at`: Optional[datetime]
   - `click_count`: int (default 0)
   - `custom_alias`: bool (default False)

3. Methods on Link:
   - `is_expired() -> bool`: Check if current time > expires_at
   - `is_accessible() -> bool`: Active and not expired
   - `increment_clicks() -> None`: Increment click count if accessible
   - `disable() -> None`: Set status to DISABLED
   - `to_dict() -> dict`: Convert to dictionary

### Example Usage

```python
from datetime import datetime, timedelta

# Create active link
link = Link(
    code="abc123",
    original_url="https://example.com/very/long/url",
    status=LinkStatus.ACTIVE,
    created_at=datetime.now(),
    expires_at=datetime.now() + timedelta(days=7)
)

# Check accessibility
if link.is_accessible():
    link.increment_clicks()
    print(f"Clicks: {link.click_count}")

# Disable link
link.disable()
assert not link.is_accessible()
```

---

## Exercise 2: Storage with Protocols

**File**: `exercises/module2/exercise2.py`

### Requirements

Implement multiple storage backends using Protocols:

1. **LinkStorage** protocol
   - `save(link: Link) -> None`
   - `get(code: str) -> Optional[Link]`
   - `exists(code: str) -> bool`
   - `delete(code: str) -> bool`
   - `list_all() -> List[Link]`

2. **InMemoryStorage** implementation
   - Store links in a dictionary
   - Implement all protocol methods

3. **FileStorage** implementation
   - Store links in a JSON file
   - Implement all protocol methods
   - Handle file operations safely

4. **CodeGenerator** protocol
   - `generate(length: int) -> str`

5. **RandomCodeGenerator** implementation
   - Generate random alphanumeric codes
   - Ensure uniqueness by checking storage

### Example Usage

```python
# Use in-memory storage
memory_storage = InMemoryStorage()
link = Link(...)
memory_storage.save(link)
retrieved = memory_storage.get("abc123")

# Switch to file storage (same interface!)
file_storage = FileStorage("links.json")
file_storage.save(link)

# Use code generator
generator = RandomCodeGenerator(memory_storage)
code = generator.generate(6)  # e.g., "xY7k2p"
```

---

## Exercise 3: Service Layer with Dependency Injection

**File**: `exercises/module2/exercise3.py`

### Requirements

Build the service layer with dependency injection:

1. **URLValidator** protocol
   - `is_valid(url: str) -> bool`

2. **SimpleURLValidator** implementation
   - Check URL format (starts with http:// or https://)
   - Check URL length (not too long)
   - Optional: Check if domain is reachable

3. **LinkService** class
   - Dependencies (injected via __init__):
     - `storage`: LinkStorage
     - `generator`: CodeGenerator
     - `validator`: URLValidator
   - Methods:
     - `create_link(url: str, custom_code: Optional[str], expires_at: Optional[datetime]) -> Link`
     - `get_link(code: str) -> Link`
     - `resolve_url(code: str) -> str` (returns original URL and tracks click)
     - `disable_link(code: str) -> bool`
     - `get_stats(code: str) -> dict`

4. **Custom Exceptions**
   - `LinkNotFoundError`
   - `LinkExpiredError`
   - `InvalidURLError`
   - `DuplicateCodeError`

### Business Rules

- Validate URLs before creating links
- Check if custom code already exists
- Track clicks only for accessible links
- Expired links should raise LinkExpiredError
- Deleted/disabled links should raise appropriate errors

### Example Usage

```python
# Set up dependencies
storage = InMemoryStorage()
generator = RandomCodeGenerator(storage)
validator = SimpleURLValidator()

# Create service with injection
service = LinkService(
    storage=storage,
    generator=generator,
    validator=validator
)

# Create link
link = service.create_link(
    url="https://example.com",
    custom_code=None,  # Auto-generate
    expires_at=None  # No expiration
)
print(f"Shortened to: {link.code}")

# Resolve URL (tracks click)
try:
    original_url = service.resolve_url(link.code)
    print(f"Redirecting to: {original_url}")
except LinkExpiredError:
    print("Link has expired")

# Get statistics
stats = service.get_stats(link.code)
print(f"Clicks: {stats['click_count']}")
```

---

## Exercise 4: Complete System with Rate Limiting

**File**: `exercises/module2/exercise4.py`

### Requirements

Build the complete URL shortener with analytics and rate limiting:

1. **Analytics** protocol
   - `track_creation(code: str, metadata: dict) -> None`
   - `track_click(code: str, metadata: dict) -> None`
   - `get_stats(code: str) -> dict`

2. **SimpleAnalytics** implementation
   - Store events in memory
   - Track:
     - Total clicks
     - Unique visitors (by IP)
     - Click timestamps
     - Referrers

3. **RateLimiter** protocol
   - `is_allowed(key: str) -> bool`
   - `reset(key: str) -> None`

4. **SlidingWindowRateLimiter** implementation
   - Limit requests per time window
   - Use sliding window algorithm
   - Example: 10 requests per minute

5. **AdvancedLinkService** class
   - Extends LinkService
   - Add analytics tracking
   - Add rate limiting
   - Methods:
     - `create_link_with_analytics(...)`
     - `resolve_url_with_rate_limit(code: str, client_ip: str, ...)`
     - `get_detailed_stats(code: str) -> dict`

### Example Usage

```python
# Set up all dependencies
storage = InMemoryStorage()
generator = RandomCodeGenerator(storage)
validator = SimpleURLValidator()
analytics = SimpleAnalytics()
rate_limiter = SlidingWindowRateLimiter(
    max_requests=10,
    window_seconds=60
)

# Create advanced service
service = AdvancedLinkService(
    storage=storage,
    generator=generator,
    validator=validator,
    analytics=analytics,
    rate_limiter=rate_limiter
)

# Create link with analytics
link = service.create_link_with_analytics(
    url="https://example.com",
    custom_code="promo",
    metadata={"campaign": "summer_sale"}
)

# Resolve with rate limiting
client_ip = "192.168.1.1"
for i in range(15):
    try:
        url = service.resolve_url_with_rate_limit(
            code="promo",
            client_ip=client_ip,
            referrer="https://google.com"
        )
        print(f"Request {i+1}: Success")
    except RateLimitError:
        print(f"Request {i+1}: Rate limit exceeded")

# Get detailed statistics
stats = service.get_detailed_stats("promo")
print(f"Total clicks: {stats['total_clicks']}")
print(f"Unique visitors: {stats['unique_visitors']}")
print(f"Average clicks per day: {stats['avg_clicks_per_day']}")
```

---

## 🎯 Challenge Extensions

### Challenge 1: QR Code Generation
Add QR code generation for shortened links:
- Protocol for QR code generator
- Generate QR codes as PNG/SVG
- Store or generate on-demand

### Challenge 2: Link Expiration Worker
Background job to clean up expired links:
- Scan for expired links
- Archive or delete them
- Send notifications

### Challenge 3: A/B Testing
Support A/B testing with link variants:
- One short code, multiple destination URLs
- Random or weighted distribution
- Track conversion rates

### Challenge 4: API Versioning
Implement versioned APIs:
- Support v1 and v2 simultaneously
- Different response formats
- Graceful deprecation

### Challenge 5: Caching Layer
Add caching for frequently accessed links:
- Cache protocol
- LRU cache implementation
- Cache invalidation strategy

## ✅ Checklist

Before moving to the next module, ensure you can:

- [ ] Use Enums for state management
- [ ] Define Protocols for interfaces
- [ ] Implement multiple backends for same protocol
- [ ] Use dependency injection
- [ ] Create custom exception hierarchies
- [ ] Implement rate limiting
- [ ] Track analytics events
- [ ] Handle error cases gracefully
- [ ] Write clean service layer code
- [ ] Design for testability

## 🚀 Next Module

Ready for performance optimization? Move on to [Module 3: Caching & Performance](../module3/theory.md)!

---

!!! tip "Testing Your Service"
    Try switching between different storage implementations without changing the service code. That's the power of dependency injection!

