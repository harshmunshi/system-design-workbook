# Module 2: API Design & Service Communication

## 🎯 Learning Objectives

By the end of this module, you will:

- Design clean, maintainable REST APIs
- Use Enums for state management and constants
- Implement Protocols for interface definition
- Apply Abstract Base Classes (ABC) for polymorphism
- Understand service boundaries and communication patterns
- Handle errors gracefully in distributed systems

## 📦 Real-World Example: URL Shortener Service

We'll build a URL shortener service similar to bit.ly, TinyURL, or Rebrandly.

### System Requirements

Our URL shortener needs to:

1. **Shorten URLs**: Convert long URLs to short codes
2. **Redirect users**: Navigate from short URL to original
3. **Track analytics**: Count clicks, sources, timestamps
4. **Handle expiration**: Support temporary links
5. **Custom aliases**: Allow users to create branded short links
6. **Rate limiting**: Prevent abuse
7. **Multiple backends**: Support different storage implementations

### Why This Example?

URL shorteners demonstrate:
- Clear API design principles
- State management (active, expired, deleted)
- Service communication patterns
- Multiple implementation strategies
- Real-world scalability concerns

## 🐍 Python Concepts

### 1. Enums

Enums provide type-safe constants and state management.

#### Basic Enum

```python
from enum import Enum, auto

class LinkStatus(Enum):
    """Status of a shortened link."""
    ACTIVE = "active"
    EXPIRED = "expired"
    DISABLED = "disabled"
    DELETED = "deleted"

class AnalyticsEvent(Enum):
    """Types of analytics events."""
    CLICK = auto()
    CREATED = auto()
    UPDATED = auto()
    DELETED = auto()
```

#### Advanced Enum Features

```python
from enum import Enum, IntEnum

class HttpStatus(IntEnum):
    """HTTP status codes as enum."""
    OK = 200
    CREATED = 201
    BAD_REQUEST = 400
    NOT_FOUND = 404
    INTERNAL_ERROR = 500
    
    def is_success(self) -> bool:
        """Check if status is successful."""
        return 200 <= self.value < 300
    
    def is_error(self) -> bool:
        """Check if status is an error."""
        return self.value >= 400

# Usage
status = HttpStatus.OK
print(status.is_success())  # True
print(status.value)  # 200
```

#### Enum with Methods

```python
from enum import Enum
from datetime import timedelta

class LinkExpiration(Enum):
    """Predefined expiration periods."""
    ONE_HOUR = ("1h", timedelta(hours=1))
    ONE_DAY = ("1d", timedelta(days=1))
    ONE_WEEK = ("1w", timedelta(weeks=1))
    ONE_MONTH = ("1m", timedelta(days=30))
    NEVER = ("never", None)
    
    def __init__(self, code: str, duration: timedelta | None):
        self.code = code
        self.duration = duration
    
    @classmethod
    def from_code(cls, code: str) -> 'LinkExpiration':
        """Get expiration by code."""
        for exp in cls:
            if exp.code == code:
                return exp
        raise ValueError(f"Unknown expiration code: {code}")

# Usage
exp = LinkExpiration.ONE_DAY
print(exp.duration)  # 1 day, 0:00:00
```

!!! tip "When to Use Enums"
    - Fixed set of related constants
    - State machines
    - Configuration options
    - Type-safe choices in APIs

### 2. Protocols

Protocols enable structural subtyping (duck typing with type checking).

#### Basic Protocol

```python
from typing import Protocol

class URLStorage(Protocol):
    """Protocol for URL storage backends."""
    
    def save(self, short_code: str, url: str) -> None:
        """Save a URL mapping."""
        ...
    
    def get(self, short_code: str) -> str | None:
        """Retrieve original URL."""
        ...
    
    def delete(self, short_code: str) -> bool:
        """Delete a URL mapping."""
        ...

# Any class with these methods satisfies the protocol
class InMemoryStorage:
    def __init__(self):
        self._data = {}
    
    def save(self, short_code: str, url: str) -> None:
        self._data[short_code] = url
    
    def get(self, short_code: str) -> str | None:
        return self._data.get(short_code)
    
    def delete(self, short_code: str) -> bool:
        if short_code in self._data:
            del self._data[short_code]
            return True
        return False

# This works without explicit inheritance!
def shorten_url(url: str, storage: URLStorage) -> str:
    code = generate_code()
    storage.save(code, url)
    return code
```

#### Protocol with Properties

```python
from typing import Protocol

class Cacheable(Protocol):
    """Protocol for cacheable objects."""
    
    @property
    def cache_key(self) -> str:
        """Get cache key for this object."""
        ...
    
    @property
    def cache_ttl(self) -> int:
        """Get cache TTL in seconds."""
        ...

class ShortenedLink:
    def __init__(self, code: str, url: str):
        self.code = code
        self.url = url
    
    @property
    def cache_key(self) -> str:
        return f"link:{self.code}"
    
    @property
    def cache_ttl(self) -> int:
        return 3600  # 1 hour

# Works with any Cacheable object
def cache_object(obj: Cacheable, cache) -> None:
    cache.set(obj.cache_key, obj, ttl=obj.cache_ttl)
```

### 3. Abstract Base Classes (ABC)

ABCs enforce that subclasses implement specific methods.

#### Basic ABC

```python
from abc import ABC, abstractmethod

class BaseAnalytics(ABC):
    """Abstract base for analytics implementations."""
    
    @abstractmethod
    def track_click(self, short_code: str, metadata: dict) -> None:
        """Track a click event."""
        pass
    
    @abstractmethod
    def get_stats(self, short_code: str) -> dict:
        """Get statistics for a short code."""
        pass
    
    def log(self, message: str) -> None:
        """Common logging (not abstract)."""
        print(f"[Analytics] {message}")

# Must implement all abstract methods
class SimpleAnalytics(BaseAnalytics):
    def __init__(self):
        self._clicks = {}
    
    def track_click(self, short_code: str, metadata: dict) -> None:
        if short_code not in self._clicks:
            self._clicks[short_code] = []
        self._clicks[short_code].append(metadata)
        self.log(f"Tracked click for {short_code}")
    
    def get_stats(self, short_code: str) -> dict:
        clicks = self._clicks.get(short_code, [])
        return {"total_clicks": len(clicks), "clicks": clicks}
```

#### ABC with Properties

```python
from abc import ABC, abstractmethod

class BaseRepository(ABC):
    """Abstract repository pattern."""
    
    @abstractmethod
    def save(self, entity) -> None:
        """Save an entity."""
        pass
    
    @abstractmethod
    def get(self, id: str):
        """Get entity by ID."""
        pass
    
    @property
    @abstractmethod
    def storage_type(self) -> str:
        """Get storage type name."""
        pass

class PostgresRepository(BaseRepository):
    def save(self, entity) -> None:
        # Implementation
        pass
    
    def get(self, id: str):
        # Implementation
        pass
    
    @property
    def storage_type(self) -> str:
        return "postgresql"
```

### 4. Dependency Injection

Decouple components for testability and flexibility.

```python
from typing import Protocol
from dataclasses import dataclass

# Define interfaces
class URLValidator(Protocol):
    def is_valid(self, url: str) -> bool: ...

class CodeGenerator(Protocol):
    def generate(self) -> str: ...

class Storage(Protocol):
    def save(self, code: str, url: str) -> None: ...

# Service depends on abstractions, not concrete implementations
@dataclass
class URLShortenerService:
    """Service with injected dependencies."""
    validator: URLValidator
    generator: CodeGenerator
    storage: Storage
    
    def shorten(self, url: str) -> str:
        """Shorten a URL using injected dependencies."""
        if not self.validator.is_valid(url):
            raise ValueError("Invalid URL")
        
        code = self.generator.generate()
        self.storage.save(code, url)
        return code

# Different implementations can be injected
class SimpleValidator:
    def is_valid(self, url: str) -> bool:
        return url.startswith(("http://", "https://"))

class RandomCodeGenerator:
    def generate(self) -> str:
        import random
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=6))

class DictStorage:
    def __init__(self):
        self._data = {}
    
    def save(self, code: str, url: str) -> None:
        self._data[code] = url

# Compose the service
service = URLShortenerService(
    validator=SimpleValidator(),
    generator=RandomCodeGenerator(),
    storage=DictStorage()
)
```

## 🏗️ System Design Concepts

### API Design Principles

#### 1. **RESTful Design**

```python
from enum import Enum
from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class HTTPMethod(Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"

# Request models
class CreateLinkRequest(BaseModel):
    """POST /api/links"""
    url: HttpUrl
    custom_alias: Optional[str] = None
    expires_at: Optional[datetime] = None

class UpdateLinkRequest(BaseModel):
    """PUT /api/links/{code}"""
    url: Optional[HttpUrl] = None
    expires_at: Optional[datetime] = None
    status: Optional[LinkStatus] = None

# Response models
class LinkResponse(BaseModel):
    """Response for link operations."""
    code: str
    original_url: str
    short_url: str
    status: LinkStatus
    created_at: datetime
    expires_at: Optional[datetime]
    click_count: int

class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    message: str
    status_code: int
```

#### 2. **Service Boundaries**

```python
from abc import ABC, abstractmethod

# Domain layer - business logic
class LinkDomain:
    """Domain model with business logic."""
    def __init__(self, code: str, url: str):
        self.code = code
        self.url = url
        self.status = LinkStatus.ACTIVE
        self.click_count = 0
    
    def is_accessible(self) -> bool:
        """Check if link is accessible."""
        return self.status == LinkStatus.ACTIVE
    
    def increment_clicks(self) -> None:
        """Track a click."""
        if self.is_accessible():
            self.click_count += 1

# Application layer - orchestration
class LinkService:
    """Application service coordinating operations."""
    def __init__(
        self,
        repository: 'LinkRepository',
        analytics: 'AnalyticsService',
        cache: 'CacheService'
    ):
        self._repository = repository
        self._analytics = analytics
        self._cache = cache
    
    def create_link(self, url: str) -> str:
        """Business logic for creating links."""
        # Validate, generate code, save, track
        pass
    
    def redirect(self, code: str) -> str:
        """Business logic for redirects."""
        # Check cache, get from DB, track click, update cache
        pass

# Infrastructure layer - external systems
class LinkRepository(ABC):
    """Repository for data persistence."""
    @abstractmethod
    def save(self, link: LinkDomain) -> None: ...
    
    @abstractmethod
    def get(self, code: str) -> Optional[LinkDomain]: ...
```

### Error Handling Patterns

#### 1. **Custom Exceptions**

```python
from enum import Enum

class ErrorCode(Enum):
    """Error codes for the API."""
    LINK_NOT_FOUND = "LINK_NOT_FOUND"
    INVALID_URL = "INVALID_URL"
    LINK_EXPIRED = "LINK_EXPIRED"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    DUPLICATE_ALIAS = "DUPLICATE_ALIAS"

class URLShortenerError(Exception):
    """Base exception for URL shortener."""
    def __init__(self, code: ErrorCode, message: str):
        self.code = code
        self.message = message
        super().__init__(message)

class LinkNotFoundError(URLShortenerError):
    """Link does not exist."""
    def __init__(self, short_code: str):
        super().__init__(
            ErrorCode.LINK_NOT_FOUND,
            f"Link with code '{short_code}' not found"
        )

class LinkExpiredError(URLShortenerError):
    """Link has expired."""
    def __init__(self, short_code: str):
        super().__init__(
            ErrorCode.LINK_EXPIRED,
            f"Link '{short_code}' has expired"
        )
```

#### 2. **Result Pattern**

```python
from typing import Generic, TypeVar, Union
from dataclasses import dataclass

T = TypeVar('T')
E = TypeVar('E')

@dataclass
class Success(Generic[T]):
    """Successful result."""
    value: T
    
    def is_success(self) -> bool:
        return True
    
    def is_error(self) -> bool:
        return False

@dataclass
class Error(Generic[E]):
    """Error result."""
    error: E
    
    def is_success(self) -> bool:
        return False
    
    def is_error(self) -> bool:
        return True

Result = Union[Success[T], Error[E]]

# Usage
def shorten_url(url: str) -> Result[str, str]:
    """Returns either Success with code or Error with message."""
    if not url.startswith("http"):
        return Error("Invalid URL format")
    
    code = generate_code()
    return Success(code)

# Handle result
result = shorten_url("https://example.com")
if result.is_success():
    print(f"Shortened to: {result.value}")
else:
    print(f"Error: {result.error}")
```

### Rate Limiting

```python
from typing import Protocol
from datetime import datetime, timedelta
from collections import defaultdict

class RateLimiter(Protocol):
    """Protocol for rate limiting implementations."""
    def is_allowed(self, key: str) -> bool: ...
    def reset(self, key: str) -> None: ...

class SlidingWindowRateLimiter:
    """Rate limiter using sliding window algorithm."""
    
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window = timedelta(seconds=window_seconds)
        self._requests = defaultdict(list)
    
    def is_allowed(self, key: str) -> bool:
        """Check if request is allowed."""
        now = datetime.now()
        
        # Remove old requests outside window
        cutoff = now - self.window
        self._requests[key] = [
            req_time for req_time in self._requests[key]
            if req_time > cutoff
        ]
        
        # Check limit
        if len(self._requests[key]) >= self.max_requests:
            return False
        
        # Allow and record request
        self._requests[key].append(now)
        return True
    
    def reset(self, key: str) -> None:
        """Reset rate limit for key."""
        self._requests[key] = []
```

## 💡 Design Trade-offs

### Protocols vs ABC

| Aspect | Protocols | Abstract Base Classes |
|--------|-----------|----------------------|
| **Inheritance** | Not required | Required |
| **Type Checking** | Structural | Nominal |
| **Runtime Check** | No | Yes (with ABC registration) |
| **Flexibility** | High | Medium |
| **Use Case** | Duck typing, third-party code | Framework design, strict contracts |

**Use Protocols when:**
- You want structural typing
- Working with third-party code
- Maximum flexibility
- Type hints for existing code

**Use ABC when:**
- You need runtime enforcement
- Building frameworks
- Explicit inheritance desired
- Template method pattern

### API Design Trade-offs

#### Versioning Strategies

```python
from enum import Enum

class APIVersion(Enum):
    """API version enum."""
    V1 = "v1"
    V2 = "v2"

# URL versioning: /api/v1/links vs /api/v2/links
# Header versioning: Accept: application/vnd.api+json;version=1
# Parameter versioning: /api/links?version=1
```

#### Sync vs Async

```python
# Synchronous API (simpler, blocks)
class SyncLinkService:
    def create_link(self, url: str) -> str:
        # Blocking operations
        code = self._generate_code()
        self._storage.save(code, url)
        return code

# Asynchronous API (non-blocking, complex)
class AsyncLinkService:
    async def create_link(self, url: str) -> str:
        # Non-blocking operations
        code = await self._generate_code()
        await self._storage.save(code, url)
        return code
```

## 🎯 Real-World Architecture

Complete URL shortener architecture:

```python
from typing import Protocol, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

# Domain models
class LinkStatus(Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    DISABLED = "disabled"

@dataclass
class Link:
    """Domain model for a shortened link."""
    code: str
    original_url: str
    status: LinkStatus
    created_at: datetime
    expires_at: Optional[datetime] = None
    click_count: int = 0
    
    def is_expired(self) -> bool:
        """Check if link has expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def is_accessible(self) -> bool:
        """Check if link can be accessed."""
        return (
            self.status == LinkStatus.ACTIVE
            and not self.is_expired()
        )

# Protocols for dependencies
class CodeGenerator(Protocol):
    def generate(self, length: int = 6) -> str: ...

class URLValidator(Protocol):
    def validate(self, url: str) -> bool: ...

class LinkRepository(Protocol):
    def save(self, link: Link) -> None: ...
    def get(self, code: str) -> Optional[Link]: ...
    def exists(self, code: str) -> bool: ...

class Analytics(Protocol):
    def track_creation(self, code: str) -> None: ...
    def track_click(self, code: str, metadata: dict) -> None: ...

# Service layer
class LinkService:
    """Main service for URL shortening."""
    
    def __init__(
        self,
        repository: LinkRepository,
        generator: CodeGenerator,
        validator: URLValidator,
        analytics: Analytics
    ):
        self._repository = repository
        self._generator = generator
        self._validator = validator
        self._analytics = analytics
    
    def create_link(
        self,
        url: str,
        custom_code: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ) -> Link:
        """Create a shortened link."""
        # Validate URL
        if not self._validator.validate(url):
            raise ValueError("Invalid URL")
        
        # Generate or validate code
        code = custom_code or self._generator.generate()
        if self._repository.exists(code):
            raise ValueError(f"Code '{code}' already exists")
        
        # Create and save link
        link = Link(
            code=code,
            original_url=url,
            status=LinkStatus.ACTIVE,
            created_at=datetime.now(),
            expires_at=expires_at
        )
        self._repository.save(link)
        self._analytics.track_creation(code)
        
        return link
    
    def get_original_url(self, code: str) -> str:
        """Get original URL and track click."""
        link = self._repository.get(code)
        
        if link is None:
            raise LinkNotFoundError(code)
        
        if not link.is_accessible():
            if link.is_expired():
                raise LinkExpiredError(code)
            raise ValueError(f"Link '{code}' is not accessible")
        
        # Track analytics
        self._analytics.track_click(code, {"timestamp": datetime.now()})
        
        return link.original_url
```

## 🔧 Production Libraries vs. Our Implementation

### Dependency Injection Frameworks

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[dependency-injector](https://python-dependency-injector.ets-labs.org/)** | Container, lifecycle, configuration | Large applications, microservices |
| **[pinject](https://github.com/google/pinject)** | Auto-wiring, Google-style DI | Medium apps, prefer convention over config |
| **[inject](https://github.com/ivankorobkov/python-inject)** | Simple DI with decorators | Small to medium apps |

### Service Framework Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[FastAPI](https://fastapi.tiangolo.com/)** | Routing, validation, DI, docs | REST APIs, modern Python |
| **[Django](https://www.djangoproject.com/)** | Full framework with DI | Full-stack web apps |
| **[Flask-Injector](https://github.com/alecthomas/flask_injector)** | DI for Flask | Flask applications |

### What These Libraries Abstract Away

**dependency-injector handles:**
```python
# You write:
class Container(containers.DeclarativeContainer):
    config = providers.Configuration()
    
    database = providers.Singleton(Database, config.db.url)
    repository = providers.Factory(Repository, db=database)
    service = providers.Factory(Service, repo=repository)

# Library provides:
# - Automatic dependency resolution
# - Lifecycle management (singleton, factory, etc.)
# - Configuration injection
# - Circular dependency detection
# - Thread-safe containers
# - Easy testing with overrides
```

**FastAPI handles:**
```python
# You write:
@app.post("/links")
async def create_link(
    request: LinkRequest,
    service: LinkService = Depends(get_service)
):
    return service.create(request)

# FastAPI provides:
# - Request validation with Pydantic
# - Automatic dependency injection
# - OpenAPI/Swagger documentation
# - Type-based serialization
# - Exception handling
# - CORS, authentication, etc.
```

### Enum Alternatives

**Python's enum module** (standard library) is usually sufficient, but for advanced use:

| Library | Additional Features |
|---------|-------------------|
| **[aenum](https://github.com/ethanfurman/aenum)** | Advanced enum features, named tuples |
| **[strenum](https://github.com/irgeek/StrEnum)** | String enums for Python < 3.11 |

### When to Build vs. Use a Library

**Build your own when:**
- ✅ Learning DI patterns
- ✅ Very simple service layer
- ✅ Prefer explicit over magic
- ✅ Minimal dependencies

**Use a library when:**
- ✅ Multiple services with complex dependencies
- ✅ Need lifecycle management
- ✅ Configuration from multiple sources
- ✅ Large team (conventions help)
- ✅ Microservices architecture

## 📚 Key Takeaways

1. **Use Enums for constants**: Type-safe, self-documenting
2. **Protocols for flexibility**: Structure over inheritance
3. **ABC for enforcement**: When you need strict contracts
4. **Dependency injection**: Decouple components
5. **Clear error handling**: Use custom exceptions and error codes
6. **Design for testability**: Depend on abstractions
7. **Choose frameworks wisely**: Balance control vs. productivity

## 🚀 Next Steps

Ready to practice? Head to the [exercises](exercises.md) to build your own URL shortener service!

---

!!! quote "API Design Principle"
    "Design your API for your consumers, not your implementation."

