"""
Exercise 2: Product Validation with Pydantic

Use Pydantic for robust data validation.
Learn about Field constraints, custom validators, and enums.
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, validator
import uuid


# TODO: Implement ProductCategory enum
class ProductCategory(str, Enum):
    """Product categories."""
    pass


# TODO: Implement ProductCreateRequest
class ProductCreateRequest(BaseModel):
    """
    Request model for creating a product.
    
    Validation rules:
        - name: 1-200 characters, strip whitespace
        - description: optional, max 1000 characters
        - sku: format XXX-NNNN (e.g., "ELE-1234")
        - price: positive, max 2 decimal places
        - category: valid ProductCategory
        - tags: each tag 1-50 chars, normalized to lowercase
    """
    pass


# TODO: Implement ProductResponse
class ProductResponse(BaseModel):
    """
    Response model for product data.
    
    Attributes:
        id: Product ID
        name: Product name
        sku: Stock keeping unit
        price: Product price
        category: Category as string
        created_at: Creation timestamp
        is_available: Availability status
    """
    pass


# TODO: Implement ProductService
class ProductService:
    """
    Service for managing products.
    
    Methods to implement:
        - create_product(request: ProductCreateRequest) -> ProductResponse
        - get_product(product_id: str) -> Optional[ProductResponse]
    
    Should validate SKU uniqueness and generate IDs automatically.
    """
    
    def __init__(self):
        # TODO: Initialize storage for products and SKU tracking
        pass
    
    def create_product(self, request: ProductCreateRequest) -> ProductResponse:
        """
        Create a new product.
        
        Raises:
            ValueError: If SKU already exists
        """
        pass
    
    def get_product(self, product_id: str) -> Optional[ProductResponse]:
        """Get a product by ID."""
        pass


if __name__ == "__main__":
    from pydantic import ValidationError
    
    service = ProductService()
    
    # Test valid request
    try:
        request = ProductCreateRequest(
            name="Gaming Mouse",
            sku="ELE-1001",
            price=49.99,
            category=ProductCategory.ELECTRONICS,
            tags=["Gaming", "Computer"]
        )
        response = service.create_product(request)
        print(f"Created product: {response.json(indent=2)}")
    except ValidationError as e:
        print(f"Validation error: {e}")
    
    # Test invalid request
    try:
        invalid = ProductCreateRequest(
            name="",
            sku="invalid",
            price=-10,
            category=ProductCategory.ELECTRONICS
        )
    except ValidationError as e:
        print(f"\nExpected validation error: {e}")

