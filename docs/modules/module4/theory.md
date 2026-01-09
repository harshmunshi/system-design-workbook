# Module 4: Database Design & Persistence

## 🎯 Learning Objectives

By the end of this module, you will:

- Design robust database schemas
- Use generators for memory-efficient data processing
- Master async/await for concurrent database operations
- Implement transactions and handle concurrency
- Understand ACID properties in practice
- Apply database design patterns
- Handle connection pooling and resource management

## 📦 Real-World Example: Hotel Booking System

We'll build a hotel booking system similar to Booking.com or Airbnb.

### System Requirements

Our booking system needs to:

1. **Search availability**: Find available rooms for date ranges
2. **Handle bookings**: Create, modify, cancel reservations
3. **Prevent overbooking**: Ensure room isn't double-booked
4. **Process payments**: Handle transactions atomically
5. **Manage inventory**: Track room availability in real-time
6. **Handle concurrency**: Multiple users booking simultaneously
7. **Query efficiently**: Complex searches with filters

### Why This Example?

Hotel bookings demonstrate:
- Critical transactional integrity (money involved!)
- Complex concurrent access patterns
- Time-based data (availability, reservations)
- Real-world race conditions
- Need for proper database design

## 🐍 Python Concepts

### 1. Generators

Generators provide memory-efficient iteration over large datasets.

#### Basic Generator

```python
def read_large_file(filename: str):
    """Generator to read file line by line."""
    with open(filename) as f:
        for line in f:
            yield line.strip()

# Memory efficient - processes one line at a time
for line in read_large_file("large_file.txt"):
    process(line)
```

#### Generator for Database Results

```python
from typing import Iterator

def fetch_bookings_batch(db, batch_size: int = 100) -> Iterator[dict]:
    """Fetch bookings in batches using generator."""
    offset = 0
    
    while True:
        bookings = db.execute(
            "SELECT * FROM bookings LIMIT ? OFFSET ?",
            (batch_size, offset)
        ).fetchall()
        
        if not bookings:
            break
        
        for booking in bookings:
            yield dict(booking)
        
        offset += batch_size

# Process millions of records without loading all into memory
for booking in fetch_bookings_batch(db):
    process_booking(booking)
```

#### Generator Expression

```python
# Generator expression (lazy evaluation)
available_rooms = (
    room for room in all_rooms
    if room.is_available(start_date, end_date)
)

# Only evaluated when needed
first_available = next(available_rooms)
```

### 2. Async/Await

Async programming enables efficient concurrent database operations.

#### Basic Async Function

```python
import asyncio

async def fetch_room(room_id: int) -> dict:
    """Async function to fetch room data."""
    # Simulates async database call
    await asyncio.sleep(0.1)
    return {"id": room_id, "name": f"Room {room_id}"}

# Run async function
result = asyncio.run(fetch_room(1))
```

#### Concurrent Database Queries

```python
import asyncio
from typing import List

async def fetch_hotel(hotel_id: int) -> dict:
    """Fetch hotel data."""
    await asyncio.sleep(0.1)
    return {"id": hotel_id, "name": f"Hotel {hotel_id}"}

async def fetch_rooms(hotel_id: int) -> List[dict]:
    """Fetch rooms for hotel."""
    await asyncio.sleep(0.1)
    return [{"id": i, "hotel_id": hotel_id} for i in range(10)]

async def fetch_reviews(hotel_id: int) -> List[dict]:
    """Fetch reviews for hotel."""
    await asyncio.sleep(0.1)
    return [{"rating": 5, "hotel_id": hotel_id}]

async def get_hotel_details(hotel_id: int) -> dict:
    """Fetch all hotel data concurrently."""
    # Run multiple queries in parallel
    hotel, rooms, reviews = await asyncio.gather(
        fetch_hotel(hotel_id),
        fetch_rooms(hotel_id),
        fetch_reviews(hotel_id)
    )
    
    return {
        "hotel": hotel,
        "rooms": rooms,
        "reviews": reviews
    }

# Much faster than sequential queries
result = asyncio.run(get_hotel_details(1))
```

#### Async Context Managers

```python
class AsyncDatabase:
    """Async database with context manager."""
    
    async def __aenter__(self):
        """Async enter."""
        self.connection = await self.connect()
        return self.connection
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async exit."""
        await self.connection.close()

# Usage
async def query_database():
    async with AsyncDatabase() as db:
        result = await db.execute("SELECT * FROM rooms")
        return result
```

#### Async Generators

```python
async def fetch_bookings_async(db) -> AsyncIterator[dict]:
    """Async generator for database results."""
    offset = 0
    batch_size = 100
    
    while True:
        bookings = await db.fetch(
            "SELECT * FROM bookings LIMIT $1 OFFSET $2",
            batch_size, offset
        )
        
        if not bookings:
            break
        
        for booking in bookings:
            yield booking
        
        offset += batch_size

# Usage
async def process_all_bookings():
    async for booking in fetch_bookings_async(db):
        await process_booking(booking)
```

### 3. SQLAlchemy Patterns

Modern Python ORM for database operations.

#### Define Models

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class Hotel(Base):
    """Hotel model."""
    __tablename__ = 'hotels'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    address = Column(String(500))
    rooms = relationship("Room", back_populates="hotel")

class Room(Base):
    """Room model."""
    __tablename__ = 'rooms'
    
    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer, ForeignKey('hotels.id'))
    room_number = Column(String(20), nullable=False)
    room_type = Column(String(50))
    price_per_night = Column(Numeric(10, 2))
    
    hotel = relationship("Hotel", back_populates="rooms")
    bookings = relationship("Booking", back_populates="room")

class Booking(Base):
    """Booking model."""
    __tablename__ = 'bookings'
    
    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey('rooms.id'))
    guest_name = Column(String(200), nullable=False)
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime, nullable=False)
    total_price = Column(Numeric(10, 2))
    status = Column(String(20))
    
    room = relationship("Room", back_populates="bookings")
```

#### Querying

```python
from sqlalchemy.orm import Session

def find_available_rooms(
    session: Session,
    hotel_id: int,
    check_in: datetime,
    check_out: datetime
) -> List[Room]:
    """Find available rooms for date range."""
    # Rooms that don't have overlapping bookings
    unavailable_rooms = session.query(Room.id).join(Booking).filter(
        Room.hotel_id == hotel_id,
        Booking.status == 'confirmed',
        # Overlapping date logic
        Booking.check_in < check_out,
        Booking.check_out > check_in
    ).subquery()
    
    available = session.query(Room).filter(
        Room.hotel_id == hotel_id,
        ~Room.id.in_(unavailable_rooms)
    ).all()
    
    return available
```

## 🏗️ System Design Concepts

### ACID Properties

#### 1. **Atomicity**

All operations in a transaction succeed or all fail.

```python
from sqlalchemy.orm import Session

def create_booking_atomic(
    session: Session,
    room_id: int,
    guest_name: str,
    check_in: datetime,
    check_out: datetime,
    amount: float
) -> Booking:
    """Create booking atomically with payment."""
    try:
        # Start transaction
        session.begin_nested()
        
        # 1. Create booking
        booking = Booking(
            room_id=room_id,
            guest_name=guest_name,
            check_in=check_in,
            check_out=check_out,
            total_price=amount,
            status='pending'
        )
        session.add(booking)
        session.flush()  # Get booking ID
        
        # 2. Process payment
        payment = process_payment(guest_name, amount)
        if not payment.success:
            raise PaymentError("Payment failed")
        
        # 3. Confirm booking
        booking.status = 'confirmed'
        
        # Commit transaction
        session.commit()
        return booking
        
    except Exception as e:
        # Rollback on any error
        session.rollback()
        raise
```

#### 2. **Consistency**

Database remains in valid state.

```python
from sqlalchemy import CheckConstraint

class Booking(Base):
    __tablename__ = 'bookings'
    
    id = Column(Integer, primary_key=True)
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime, nullable=False)
    
    # Constraint: check_out must be after check_in
    __table_args__ = (
        CheckConstraint('check_out > check_in', name='valid_date_range'),
    )
```

#### 3. **Isolation**

Transactions don't interfere with each other.

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

def book_room_with_lock(
    session: Session,
    room_id: int,
    check_in: datetime,
    check_out: datetime
) -> Booking:
    """Book room with pessimistic locking."""
    # Lock the room row to prevent concurrent bookings
    room = session.query(Room).filter(
        Room.id == room_id
    ).with_for_update().one()
    
    # Check availability
    overlapping = session.query(Booking).filter(
        Booking.room_id == room_id,
        Booking.check_in < check_out,
        Booking.check_out > check_in,
        Booking.status == 'confirmed'
    ).first()
    
    if overlapping:
        raise BookingConflictError("Room not available")
    
    # Create booking (room is locked, safe from race conditions)
    booking = Booking(
        room_id=room_id,
        check_in=check_in,
        check_out=check_out,
        status='confirmed'
    )
    session.add(booking)
    session.commit()
    
    return booking
```

#### 4. **Durability**

Committed transactions persist even after crashes.

```python
# Ensured by database configuration
# - Write-ahead logging (WAL)
# - Fsync settings
# - Replication

def configure_database():
    """Database configuration for durability."""
    engine = create_engine(
        "postgresql://...",
        pool_pre_ping=True,  # Check connection health
        echo=True,  # Log SQL
        # Other durability settings handled by DB
    )
    return engine
```

### Concurrency Patterns

#### Optimistic Locking

```python
from sqlalchemy import Column, Integer

class Booking(Base):
    __tablename__ = 'bookings'
    
    id = Column(Integer, primary_key=True)
    version = Column(Integer, nullable=False, default=1)
    # ... other fields

def update_booking_optimistic(session: Session, booking_id: int, updates: dict):
    """Update with optimistic locking."""
    booking = session.query(Booking).filter(
        Booking.id == booking_id
    ).one()
    
    old_version = booking.version
    
    # Apply updates
    for key, value in updates.items():
        setattr(booking, key, value)
    
    # Increment version
    booking.version += 1
    
    # Update only if version hasn't changed
    result = session.query(Booking).filter(
        Booking.id == booking_id,
        Booking.version == old_version
    ).update({
        **updates,
        'version': old_version + 1
    })
    
    if result == 0:
        raise ConcurrentModificationError("Booking was modified by another transaction")
    
    session.commit()
```

#### Connection Pooling

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    "postgresql://user:pass@localhost/db",
    poolclass=QueuePool,
    pool_size=20,  # Normal connections
    max_overflow=10,  # Extra connections under load
    pool_timeout=30,  # Wait 30s for connection
    pool_recycle=3600,  # Recycle connections after 1 hour
)

# Context manager ensures connection returns to pool
def query_with_pool(engine):
    with engine.connect() as connection:
        result = connection.execute("SELECT * FROM rooms")
        return result.fetchall()
```

### Query Optimization

```python
from sqlalchemy import Index
from sqlalchemy.orm import joinedload

# Add indexes for common queries
class Booking(Base):
    __tablename__ = 'bookings'
    
    # ... columns
    
    __table_args__ = (
        Index('idx_booking_dates', 'check_in', 'check_out'),
        Index('idx_booking_room_status', 'room_id', 'status'),
    )

# Eager loading to prevent N+1 queries
def get_bookings_with_rooms(session: Session) -> List[Booking]:
    """Get bookings with rooms in single query."""
    bookings = session.query(Booking).options(
        joinedload(Booking.room).joinedload(Room.hotel)
    ).all()
    
    return bookings

# Batch processing with generators
def process_all_bookings(session: Session):
    """Process bookings efficiently."""
    batch_size = 1000
    offset = 0
    
    while True:
        bookings = session.query(Booking).limit(
            batch_size
        ).offset(offset).all()
        
        if not bookings:
            break
        
        for booking in bookings:
            yield booking
        
        offset += batch_size
        session.expunge_all()  # Clear session to free memory
```

## 💡 Design Trade-offs

### Database Choices

| Database Type | Pros | Cons | Use Case |
|---------------|------|------|----------|
| **PostgreSQL** | ACID, complex queries, reliable | Vertical scaling limits | Transactional systems |
| **MySQL** | Fast reads, widely supported | Less advanced features | Web applications |
| **MongoDB** | Flexible schema, scales horizontally | No transactions (older versions) | Rapid development |
| **Redis** | Extremely fast, versatile | In-memory only | Caching, sessions |

### Locking Strategies

| Strategy | When to Use | Pros | Cons |
|----------|-------------|------|------|
| **Optimistic** | Low contention | Better performance | Retry logic needed |
| **Pessimistic** | High contention | Prevents conflicts | Lower throughput |
| **No locks** | Read-only or idempotent | Maximum performance | Risk of conflicts |

## 🎯 Real-World Architecture

Complete booking system:

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager
from typing import AsyncIterator

class BookingService:
    """Complete booking service with async database."""
    
    def __init__(self, database_url: str):
        self.engine = create_async_engine(
            database_url,
            echo=True,
            pool_size=20,
            max_overflow=10
        )
        self.SessionLocal = sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    @asynccontextmanager
    async def get_session(self) -> AsyncIterator[AsyncSession]:
        """Get database session with automatic cleanup."""
        async with self.SessionLocal() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
    
    async def search_availability(
        self,
        hotel_id: int,
        check_in: datetime,
        check_out: datetime,
        guests: int
    ) -> List[Room]:
        """Search for available rooms."""
        async with self.get_session() as session:
            # Complex query with joins
            unavailable = await session.execute(
                select(Room.id)
                .join(Booking)
                .where(
                    Room.hotel_id == hotel_id,
                    Booking.status == 'confirmed',
                    Booking.check_in < check_out,
                    Booking.check_out > check_in
                )
            )
            unavailable_ids = {row[0] for row in unavailable}
            
            # Get available rooms
            result = await session.execute(
                select(Room)
                .where(
                    Room.hotel_id == hotel_id,
                    Room.max_guests >= guests,
                    ~Room.id.in_(unavailable_ids)
                )
            )
            
            return result.scalars().all()
    
    async def create_booking(
        self,
        room_id: int,
        guest_name: str,
        check_in: datetime,
        check_out: datetime
    ) -> Booking:
        """Create booking with proper locking."""
        async with self.get_session() as session:
            # Lock room to prevent double booking
            result = await session.execute(
                select(Room)
                .where(Room.id == room_id)
                .with_for_update()
            )
            room = result.scalar_one()
            
            # Check no overlapping bookings
            overlap = await session.execute(
                select(Booking)
                .where(
                    Booking.room_id == room_id,
                    Booking.status == 'confirmed',
                    Booking.check_in < check_out,
                    Booking.check_out > check_in
                )
            )
            
            if overlap.first():
                raise BookingConflictError("Room already booked")
            
            # Calculate price
            nights = (check_out - check_in).days
            total_price = room.price_per_night * nights
            
            # Create booking
            booking = Booking(
                room_id=room_id,
                guest_name=guest_name,
                check_in=check_in,
                check_out=check_out,
                total_price=total_price,
                status='confirmed'
            )
            
            session.add(booking)
            await session.flush()
            
            return booking
```

## 🔧 Production Libraries vs. Our Implementation

### ORM & Database Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[SQLAlchemy](https://www.sqlalchemy.org/)** | SQL, connection pooling, ORM | Complex queries, multiple databases |
| **[Django ORM](https://docs.djangoproject.com/en/stable/topics/db/)** | Full ORM with migrations | Django projects |
| **[Tortoise ORM](https://tortoise.github.io/)** | Async ORM | Async applications (FastAPI, etc.) |
| **[Piccolo](https://piccolo-orm.com/)** | Async ORM with admin | Modern async apps |
| **[Peewee](http://docs.peewee-orm.com/)** | Lightweight ORM | Small to medium projects |
| **[databases](https://github.com/encode/databases)** | Async database support | Async without full ORM |

### Migration Tools

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[Alembic](https://alembic.sqlalchemy.org/)** | Schema migrations | SQLAlchemy projects |
| **[Django Migrations](https://docs.djangoproject.com/en/stable/topics/migrations/)** | Auto-generated migrations | Django projects |
| **[Flyway](https://flywaydb.org/)** | Version-based migrations | Polyglot teams |

### What These Libraries Abstract Away

**SQLAlchemy provides:**
```python
# You write:
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    bookings = relationship("Booking", back_populates="user")

with Session(engine) as session:
    users = session.query(User).filter(User.id > 10).all()

# Library handles:
# - SQL generation (dialect-specific)
# - Connection pooling
# - Transaction management
# - Lazy loading / eager loading
# - Query optimization
# - Type conversion
# - Relationship management
# - Schema reflection
# - Migration support (via Alembic)
# - Connection retry logic
# - Statement caching
```

**Tortoise ORM provides:**
```python
from tortoise import fields
from tortoise.models import Model

# You write:
class User(Model):
    id = fields.IntField(pk=True)
    email = fields.CharField(max_length=255, unique=True)
    bookings = fields.ReverseRelation["Booking"]

users = await User.filter(email__icontains="@example.com")

# Library handles:
# - Async query execution
# - Connection pooling (async)
# - Automatic schema generation
# - Query building (Django-like)
# - Transactions (async)
# - Pydantic integration
# - Multiple database support
# - No N+1 queries (prefetch)
```

### Connection Pooling Libraries

| Library | Purpose |
|---------|---------|
| **[psycopg2.pool](https://www.psycopg.org/docs/pool.html)** | PostgreSQL connection pooling |
| **[asyncpg](https://github.com/MagicStack/asyncpg)** | Fast async PostgreSQL driver |
| **[aiomysql](https://github.com/aio-libs/aiomysql)** | Async MySQL/MariaDB |

### Async Libraries

| Library | What It Provides |
|---------|-----------------|
| **[asyncio](https://docs.python.org/3/library/asyncio.html)** | Built-in async framework |
| **[aiofiles](https://github.com/Tinche/aiofiles)** | Async file I/O |
| **[aioredis](https://github.com/aio-libs/aioredis-py)** | Async Redis client |

### What You Still Need to Handle

Even with libraries, you must handle:
- **Business logic**: Validation rules, workflows
- **Concurrency strategy**: Optimistic vs. pessimistic locking
- **Data modeling**: Schema design, relationships
- **Indexing strategy**: What and when to index
- **Backup/recovery**: Data durability
- **Monitoring**: Query performance, connection health

### Example: Raw SQL vs. ORM

```python
# Manual implementation (vulnerable, verbose):
cursor.execute(
    "SELECT * FROM bookings WHERE room_id = %s AND status = %s",
    (room_id, 'confirmed')
)
results = cursor.fetchall()
# Manual: connection handling, SQL injection risk, no typing

# SQLAlchemy (safe, typed):
bookings = session.query(Booking).filter(
    Booking.room_id == room_id,
    Booking.status == 'confirmed'
).all()
# Automatic: parameterization, connection pooling, type checking

# Tortoise ORM (async, safe):
bookings = await Booking.filter(
    room_id=room_id,
    status='confirmed'
)
# Bonus: Async, Pydantic schemas, no N+1 queries
```

### When to Build vs. Use a Library

**Build your own when:**
- ✅ Learning database fundamentals
- ✅ Extremely simple CRUD
- ✅ Performance-critical, simple queries
- ✅ Embedded databases (SQLite for config)

**Use an ORM when:**
- ✅ Complex relationships
- ✅ Multiple database support needed
- ✅ Team collaboration (consistency)
- ✅ Need migrations
- ✅ Time to market critical
- ✅ Security is paramount (SQL injection prevention)

**Use raw SQL when:**
- ✅ Complex analytical queries
- ✅ Database-specific features
- ✅ Performance optimization needed
- ✅ Bulk operations
- ✅ Data warehousing

## 📚 Key Takeaways

1. **Use generators**: For memory-efficient data processing
2. **Async for I/O**: Concurrent database operations
3. **Transactions are critical**: Especially with money
4. **Lock appropriately**: Prevent race conditions
5. **Index strategically**: Optimize common queries
6. **Pool connections**: Reuse expensive resources
7. **Test concurrency**: Simulate real-world load
8. **Choose the right abstraction**: Raw SQL, query builder, or ORM based on needs

## 🚀 Next Steps

Ready to build? Head to the [exercises](exercises.md) to implement your booking system!

---

!!! quote "Database Design Principle"
    "Design for the queries you'll run, not the data you'll store."

