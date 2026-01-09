# Module 4: Exercises

Build a hotel booking system with proper database design, transactions, and concurrency control!

## 🎯 Exercise Overview

Build a complete booking system:

1. **Exercise 1**: Database models and schema design
2. **Exercise 2**: Generators for batch processing
3. **Exercise 3**: Async database operations
4. **Exercise 4**: Complete booking system with transactions

## 📁 Setup

```bash
cd exercises/module4
```

## Exercise 1: Database Models

**File**: `exercises/module4/exercise1.py`

### Requirements

Design the database schema using SQLAlchemy:

1. **Hotel** model
   - id, name, address, city, rating
   - Relationship to rooms

2. **Room** model
   - id, hotel_id, room_number, room_type
   - price_per_night, max_guests
   - Relationship to hotel and bookings
   - Indexes on common queries

3. **Booking** model
   - id, room_id, guest_name, guest_email
   - check_in, check_out, total_price
   - status (pending, confirmed, cancelled)
   - created_at, updated_at
   - Proper constraints and indexes

4. **Query functions**
   - `find_hotels_by_city(city: str) -> List[Hotel]`
   - `find_rooms_by_type(hotel_id: int, room_type: str) -> List[Room]`
   - `get_bookings_for_date(date: datetime) -> List[Booking]`

### Constraints

- check_out > check_in
- status in ['pending', 'confirmed', 'cancelled']
- price_per_night > 0
- max_guests > 0

### Example Usage

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Create database
engine = create_engine('sqlite:///hotel.db')
Base.metadata.create_all(engine)

# Add data
with Session(engine) as session:
    hotel = Hotel(
        name="Grand Hotel",
        address="123 Main St",
        city="New York",
        rating=4.5
    )
    session.add(hotel)
    
    room = Room(
        hotel=hotel,
        room_number="101",
        room_type="deluxe",
        price_per_night=200,
        max_guests=2
    )
    session.add(room)
    session.commit()
    
    # Query
    hotels = find_hotels_by_city(session, "New York")
```

---

## Exercise 2: Batch Processing with Generators

**File**: `exercises/module4/exercise2.py`

### Requirements

Implement efficient batch processing:

1. **batch_query** generator
   - Fetch records in batches
   - Yield one record at a time
   - Clear session periodically to free memory

2. **process_bookings_batch**
   - Process large number of bookings
   - Calculate statistics (total revenue, avg booking length)
   - Memory efficient for millions of records

3. **export_to_csv** generator
   - Export bookings to CSV
   - Stream processing, don't load all into memory
   - Handle large datasets

4. **find_available_rooms_generator**
   - Generator that yields available rooms
   - Check availability as you iterate
   - Stop early if needed

### Example Usage

```python
# Process millions of bookings efficiently
total_revenue = 0
booking_count = 0

for booking in batch_query(session, Booking, batch_size=1000):
    total_revenue += booking.total_price
    booking_count += 1
    
    if booking_count % 10000 == 0:
        print(f"Processed {booking_count} bookings...")

print(f"Total revenue: ${total_revenue}")

# Export without loading all into memory
with open('bookings.csv', 'w') as f:
    for row in export_to_csv(session):
        f.write(row + '\n')
```

---

## Exercise 3: Async Database Operations

**File**: `exercises/module4/exercise3.py`

### Requirements

Implement async database operations:

1. **AsyncBookingRepository**
   - `get_hotel(hotel_id: int) -> Hotel`
   - `get_rooms(hotel_id: int) -> List[Room]`
   - `get_bookings(room_id: int) -> List[Booking]`
   - All methods async

2. **Concurrent data fetching**
   - `get_hotel_details(hotel_id: int)` - fetch hotel, rooms, bookings concurrently
   - Use `asyncio.gather()`
   - Much faster than sequential

3. **Async search**
   - `search_hotels_async(city: str, min_rating: float)` - concurrent search across multiple hotels
   - `search_availability_async(criteria)` - parallel availability checks

4. **Async context manager**
   - For database sessions
   - Proper cleanup with async/await

### Example Usage

```python
import asyncio

async def main():
    repo = AsyncBookingRepository(db_url)
    
    # Fetch data concurrently
    details = await repo.get_hotel_details(hotel_id=1)
    print(f"Hotel: {details['hotel'].name}")
    print(f"Rooms: {len(details['rooms'])}")
    print(f"Bookings: {len(details['bookings'])}")
    
    # Search multiple hotels in parallel
    results = await repo.search_hotels_async(
        city="New York",
        min_rating=4.0
    )
    print(f"Found {len(results)} hotels")

asyncio.run(main())
```

---

## Exercise 4: Complete Booking System

**File**: `exercises/module4/exercise4.py`

### Requirements

Build the complete system with transactions and concurrency:

1. **BookingService** class with methods:
   - `search_availability(hotel_id, check_in, check_out, guests)` - find available rooms
   - `create_booking(room_id, guest_info, dates)` - create with proper locking
   - `cancel_booking(booking_id)` - cancel and refund
   - `modify_booking(booking_id, new_dates)` - change dates if available

2. **Transaction handling**
   - All booking operations atomic
   - Rollback on any error
   - Proper error messages

3. **Concurrency control**
   - Pessimistic locking for bookings
   - Prevent double-booking race conditions
   - Handle concurrent modifications

4. **Business rules**
   - Can't book in the past
   - Check-out must be after check-in
   - Room must accommodate guests
   - Price calculated based on nights
   - Cancellation policy (24h notice)

### Race Condition Test

```python
import concurrent.futures

def attempt_booking(service, room_id, guest_name):
    """Try to book the same room."""
    try:
        booking = service.create_booking(
            room_id=room_id,
            guest_name=guest_name,
            check_in=datetime.now() + timedelta(days=1),
            check_out=datetime.now() + timedelta(days=2)
        )
        return f"{guest_name}: Success - {booking.id}"
    except BookingConflictError as e:
        return f"{guest_name}: Failed - {e}"

# Simulate 10 people trying to book same room simultaneously
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [
        executor.submit(attempt_booking, service, room_id=1, guest_name=f"Guest{i}")
        for i in range(10)
    ]
    
    results = [f.result() for f in futures]
    for result in results:
        print(result)

# Only ONE booking should succeed
```

### Example Usage

```python
from datetime import datetime, timedelta

# Initialize service
service = BookingService(database_url)

# Search availability
check_in = datetime.now() + timedelta(days=7)
check_out = datetime.now() + timedelta(days=10)

available_rooms = service.search_availability(
    hotel_id=1,
    check_in=check_in,
    check_out=check_out,
    guests=2
)

print(f"Found {len(available_rooms)} available rooms")

# Create booking (with transaction)
try:
    booking = service.create_booking(
        room_id=available_rooms[0].id,
        guest_name="John Doe",
        guest_email="john@example.com",
        check_in=check_in,
        check_out=check_out
    )
    print(f"Booking created: {booking.id}")
    print(f"Total price: ${booking.total_price}")
except BookingConflictError:
    print("Room no longer available")
except Exception as e:
    print(f"Booking failed: {e}")

# Modify booking
try:
    new_check_out = check_out + timedelta(days=1)
    updated = service.modify_booking(
        booking_id=booking.id,
        new_check_out=new_check_out
    )
    print(f"Booking extended to {updated.check_out}")
except Exception as e:
    print(f"Modification failed: {e}")

# Cancel booking
try:
    cancelled = service.cancel_booking(booking.id)
    print(f"Booking cancelled. Refund: ${cancelled.refund_amount}")
except Exception as e:
    print(f"Cancellation failed: {e}")
```

---

## 🎯 Challenge Extensions

### Challenge 1: Overbooking Strategy
Airlines intentionally overbook:
- Allow configurable overbooking percentage
- Upgrade guests if needed
- Track historical no-show rates

### Challenge 2: Dynamic Pricing
Price varies based on demand:
- Track booking velocity
- Adjust prices algorithmically
- Seasonal pricing rules

### Challenge 3: Distributed Transactions
Multiple services involved:
- Booking service
- Payment service
- Notification service
- Implement Saga pattern

### Challenge 4: Sharding Strategy
Scale horizontally:
- Shard bookings by date range
- Shard hotels by geography
- Handle cross-shard queries

### Challenge 5: Event Sourcing
Store all changes as events:
- Booking created, modified, cancelled events
- Rebuild state from events
- Time travel queries

## ✅ Checklist

Before moving to the next module:

- [ ] Design normalized database schema
- [ ] Implement proper indexes
- [ ] Use generators for large datasets
- [ ] Write async database operations
- [ ] Handle transactions correctly
- [ ] Implement pessimistic locking
- [ ] Prevent race conditions
- [ ] Test concurrent access
- [ ] Optimize queries with EXPLAIN
- [ ] Handle connection pooling

## 🚀 Next Module

Ready for distributed systems? Move on to [Module 5: Event-Driven Architecture](../module5/theory.md)!

---

!!! warning "Testing Concurrency"
    Always test with concurrent requests! Many race conditions only appear under load.

