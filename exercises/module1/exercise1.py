"""
Exercise 1: Basic Product Models with Dataclasses

Create a product catalog using Python dataclasses.
Learn about immutability, default values, and post-init validation.
"""

from dataclasses import dataclass, field
from typing import List, Optional


# TODO: Implement Money value object
# Hint: Use @dataclass(frozen=True) to make it immutable
@dataclass
class Money:
    """
    Immutable money value object.
    
    Attributes:
        amount: The monetary amount
        currency: The currency code (default: "USD")
    """
    pass


# TODO: Implement Product entity
# Hint: Use field(default_factory=list) for mutable defaults
@dataclass
class Product:
    """
    Product entity.
    
    Attributes:
        id: Unique product identifier
        name: Product name
        sku: Stock keeping unit
        price: Product price as Money object
        quantity_available: Available quantity (default: 0)
        tags: List of tags (default: empty list)
    
    Validation (in __post_init__):
        - quantity_available cannot be negative
        - sku must not be empty
        - tags should be normalized to lowercase
    """
    pass


# TODO: Implement ProductRepository
class ProductRepository:
    """
    In-memory repository for products.
    
    Methods to implement:
        - add(product: Product) -> None
        - get(product_id: str) -> Optional[Product]
        - list_all() -> List[Product]
        - find_by_tag(tag: str) -> List[Product]
    """
    
    def __init__(self):
        # TODO: Initialize internal storage
        pass
    
    def add(self, product: Product) -> None:
        """Add a product to the repository."""
        pass
    
    def get(self, product_id: str) -> Optional[Product]:
        """Get a product by ID."""
        pass
    
    def list_all(self) -> List[Product]:
        """List all products."""
        pass
    
    def find_by_tag(self, tag: str) -> List[Product]:
        """Find products by tag (case-insensitive)."""
        pass


if __name__ == "__main__":
    # Test your implementation
    mouse = Product(
        id="1",
        name="Wireless Mouse",
        sku="MOUSE-001",
        price=Money(29.99, "USD"),
        quantity_available=50,
        tags=["Electronics", "Computer"]
    )
    
    repo = ProductRepository()
    repo.add(mouse)
    
    # Retrieve product
    retrieved = repo.get("1")
    print(f"Retrieved: {retrieved}")
    
    # Find by tag
    electronics = repo.find_by_tag("electronics")
    print(f"Electronics products: {electronics}")

