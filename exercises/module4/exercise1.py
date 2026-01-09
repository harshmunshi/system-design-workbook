"""
Exercise 1: Database Models

Design database schema using SQLAlchemy for a hotel booking system.
"""

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey,
    CheckConstraint, Index, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, Session
from datetime import datetime
from typing import List

Base = declarative_base()


# TODO: Implement Hotel model
class Hotel(Base):
    """Hotel model."""
    __tablename__ = 'hotels'
    
    # TODO: Add columns
    # - id (primary key)
    # - name
    # - address
    # - city
    # - rating
    # - relationship to rooms
    pass


# TODO: Implement Room model
class Room(Base):
    """Room model."""
    __tablename__ = 'rooms'
    
    # TODO: Add columns
    # - id (primary key)
    # - hotel_id (foreign key)
    # - room_number
    # - room_type
    # - price_per_night
    # - max_guests
    # - relationships
    # - indexes
    # - constraints (price > 0, max_guests > 0)
    pass


# TODO: Implement Booking model
class Booking(Base):
    """Booking model."""
    __tablename__ = 'bookings'
    
    # TODO: Add columns
    # - id (primary key)
    # - room_id (foreign key)
    # - guest_name
    # - guest_email
    # - check_in (datetime)
    # - check_out (datetime)
    # - total_price
    # - status ('pending', 'confirmed', 'cancelled')
    # - created_at
    # - updated_at
    # - relationships
    # - constraints (check_out > check_in, valid status)
    # - indexes for common queries
    pass


# TODO: Implement query functions
def find_hotels_by_city(session: Session, city: str) -> List[Hotel]:
    """Find all hotels in a city."""
    pass


def find_rooms_by_type(session: Session, hotel_id: int, room_type: str) -> List[Room]:
    """Find rooms of specific type in a hotel."""
    pass


def get_bookings_for_date(session: Session, date: datetime) -> List[Booking]:
    """Get all bookings that include a specific date."""
    pass


if __name__ == "__main__":
    # Create in-memory database for testing
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    # Test the models
    with Session(engine) as session:
        # Create hotel
        hotel = Hotel(
            name="Grand Hotel",
            address="123 Main St",
            city="New York",
            rating=4.5
        )
        session.add(hotel)
        session.flush()
        
        # Create room
        room = Room(
            hotel_id=hotel.id,
            room_number="101",
            room_type="deluxe",
            price_per_night=200,
            max_guests=2
        )
        session.add(room)
        session.commit()
        
        # Query
        hotels = find_hotels_by_city(session, "New York")
        print(f"Found {len(hotels)} hotels in New York")

