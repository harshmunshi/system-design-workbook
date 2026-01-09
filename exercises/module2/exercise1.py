"""
Exercise 1: Link Model with Enums

Create the core domain model for shortened links using Enums for state management.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


# TODO: Implement LinkStatus enum
class LinkStatus(Enum):
    """Status of a shortened link."""
    pass


# TODO: Implement Link dataclass
@dataclass
class Link:
    """
    Domain model for a shortened link.
    
    Attributes:
        code: The short code (e.g., "abc123")
        original_url: The full URL
        status: Current status of the link
        created_at: When the link was created
        expires_at: When the link expires (None = never)
        click_count: Number of times clicked
        custom_alias: Whether this is a custom code
    """
    pass
    
    def is_expired(self) -> bool:
        """Check if the link has expired."""
        pass
    
    def is_accessible(self) -> bool:
        """Check if link can be accessed (active and not expired)."""
        pass
    
    def increment_clicks(self) -> None:
        """Increment click count if link is accessible."""
        pass
    
    def disable(self) -> None:
        """Disable the link."""
        pass
    
    def to_dict(self) -> dict:
        """Convert link to dictionary."""
        pass


if __name__ == "__main__":
    from datetime import timedelta
    
    # Test your implementation
    link = Link(
        code="abc123",
        original_url="https://example.com/very/long/url",
        status=LinkStatus.ACTIVE,
        created_at=datetime.now(),
        expires_at=datetime.now() + timedelta(days=7)
    )
    
    print(f"Link: {link.code}")
    print(f"Is accessible: {link.is_accessible()}")
    
    # Simulate clicks
    for _ in range(5):
        link.increment_clicks()
    
    print(f"Clicks: {link.click_count}")
    
    # Disable link
    link.disable()
    print(f"After disable, accessible: {link.is_accessible()}")

