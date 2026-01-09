# Module 1: Data Modeling & Validation

## 🎯 Learning Objectives

By the end of this module, you will:

- Understand the fundamentals of data modeling in system design
- Master Python's `dataclasses` for clean data structures
- Use Pydantic for robust data validation
- Implement proper type hints and annotations
- Design data models for real-world systems
- Handle serialization and deserialization

## 📦 Real-World Example: E-commerce Product Catalog

We'll build a simplified version of an e-commerce product catalog system, similar to what you'd find in Amazon, Shopify, or any online marketplace.

### System Requirements

Our product catalog system needs to:

1. **Store product information**: name, price, inventory, descriptions
2. **Handle multiple product types**: physical products, digital products, services
3. **Validate data**: ensure prices are positive, SKUs are unique, etc.
4. **Support variants**: sizes, colors, configurations
5. **Track inventory**: quantities, locations, reservations
6. **Manage categories**: hierarchical categorization
7. **Handle pricing**: base price, discounts, currency

### Why This Example?

Product catalogs are foundational to e-commerce systems. They involve:
- Complex data structures with relationships
- Strict validation requirements (money, inventory)
- Different product types with shared and unique attributes
- Real business logic (pricing, availability)

## 🐍 Python Concepts

### 1. Dataclasses

Python's `dataclasses` (Python 3.7+) provide a clean way to create classes that primarily store data.

#### Basic Dataclass

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Product:
    """A simple product representation."""
    id: str
    name: str
    price: float
    description: Optional[str] = None
    
# Usage
product = Product(
    id="PROD-001",
    name="Wireless Mouse",
    price=29.99,
    description="Ergonomic wireless mouse"
)

print(product)
# Output: Product(id='PROD-001', name='Wireless Mouse', price=29.99, ...)
```

#### Dataclass Features

```python
from dataclasses import dataclass, field
from typing import List
from datetime import datetime

@dataclass
class Product:
    id: str
    name: str
    price: float
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Called after __init__. Use for validation or computed fields."""
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        # Ensure tags are lowercase
        self.tags = [tag.lower() for tag in self.tags]
```

!!! tip "When to Use Dataclasses"
    - Simple data containers
    - When you need `__init__`, `__repr__`, `__eq__` automatically
    - Internal data structures
    - When performance is critical (dataclasses are fast)

#### Advanced Dataclass Options

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)  # Immutable
class Money:
    amount: float
    currency: str = "USD"

@dataclass(order=True)  # Enable comparison operators
class Product:
    price: float
    name: str = field(compare=False)  # Don't use in comparison
    id: str = field(compare=False)
```

### 2. Pydantic Models

Pydantic provides data validation using Python type annotations. It's perfect for:
- API request/response models
- Configuration management
- Data that comes from external sources

#### Basic Pydantic Model

```python
from pydantic import BaseModel, Field
from typing import Optional

class Product(BaseModel):
    """A product with validation."""
    id: str
    name: str = Field(..., min_length=1, max_length=200)
    price: float = Field(gt=0, description="Price must be positive")
    description: Optional[str] = None
    
    class Config:
        # Allow validation when fields are assigned
        validate_assignment = True

# Usage
product = Product(
    id="PROD-001",
    name="Wireless Mouse",
    price=29.99
)

# Validation happens automatically
try:
    invalid = Product(id="", name="", price=-10)
except ValidationError as e:
    print(e)
```

#### Custom Validators

```python
from pydantic import BaseModel, validator, Field
from typing import List
import re

class Product(BaseModel):
    id: str
    name: str
    sku: str
    tags: List[str]
    price: float
    
    @validator('sku')
    def validate_sku(cls, v):
        """SKU must be in format: XXX-NNNN."""
        if not re.match(r'^[A-Z]{3}-\d{4}$', v):
            raise ValueError('Invalid SKU format. Expected: ABC-1234')
        return v
    
    @validator('tags')
    def validate_tags(cls, v):
        """Normalize tags."""
        return [tag.strip().lower() for tag in v if tag.strip()]
    
    @validator('price')
    def validate_price(cls, v):
        """Price must be positive and have max 2 decimal places."""
        if v <= 0:
            raise ValueError('Price must be positive')
        if round(v, 2) != v:
            raise ValueError('Price can have max 2 decimal places')
        return v
```

#### Root Validators

```python
from pydantic import BaseModel, root_validator
from datetime import datetime

class Discount(BaseModel):
    start_date: datetime
    end_date: datetime
    percentage: float
    
    @root_validator
    def check_dates(cls, values):
        """Validate relationships between fields."""
        start = values.get('start_date')
        end = values.get('end_date')
        
        if start and end and start >= end:
            raise ValueError('end_date must be after start_date')
        
        return values
```

### 3. Type Hints and Annotations

Type hints make code more maintainable and enable static type checking.

#### Basic Type Hints

```python
from typing import List, Dict, Optional, Union, Tuple

def calculate_total(
    items: List[Dict[str, Union[float, int]]],
    tax_rate: float = 0.0
) -> float:
    """Calculate total with tax."""
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    return subtotal * (1 + tax_rate)
```

#### Advanced Type Hints

```python
from typing import TypeVar, Generic, Protocol, Literal

# Type variables for generics
T = TypeVar('T')

class Repository(Generic[T]):
    """Generic repository pattern."""
    
    def __init__(self):
        self._items: Dict[str, T] = {}
    
    def add(self, id: str, item: T) -> None:
        self._items[id] = item
    
    def get(self, id: str) -> Optional[T]:
        return self._items.get(id)

# Usage
product_repo = Repository[Product]()

# Protocols (structural subtyping)
class Priceable(Protocol):
    """Any object with a price attribute."""
    price: float
    
def apply_discount(item: Priceable, discount: float) -> float:
    """Works with any object that has a price."""
    return item.price * (1 - discount)

# Literal types
ProductStatus = Literal["draft", "active", "archived"]

class Product(BaseModel):
    status: ProductStatus  # Only these three values allowed
```

## 🏗️ System Design Concepts

### Data Modeling Principles

#### 1. **Separation of Concerns**

Separate different aspects of your data model:

```python
from dataclasses import dataclass
from datetime import datetime

# Core entity
@dataclass
class Product:
    id: str
    name: str
    sku: str

# Pricing concern
@dataclass
class ProductPrice:
    product_id: str
    amount: float
    currency: str
    effective_from: datetime

# Inventory concern
@dataclass
class ProductInventory:
    product_id: str
    quantity: int
    location: str
    reserved: int = 0
```

#### 2. **Value Objects**

Immutable objects that represent values:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Money:
    """Immutable money value object."""
    amount: float
    currency: str
    
    def add(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)

@dataclass(frozen=True)
class SKU:
    """Stock Keeping Unit value object."""
    value: str
    
    def __post_init__(self):
        if not self.value:
            raise ValueError("SKU cannot be empty")
```

#### 3. **Entity Relationships**

Model relationships explicitly:

```python
from enum import Enum
from typing import List

class ProductType(Enum):
    PHYSICAL = "physical"
    DIGITAL = "digital"
    SERVICE = "service"

@dataclass
class Category:
    id: str
    name: str
    parent_id: Optional[str] = None

@dataclass
class Product:
    id: str
    name: str
    product_type: ProductType
    category_ids: List[str]
    
@dataclass
class ProductVariant:
    id: str
    product_id: str
    sku: str
    attributes: Dict[str, str]  # e.g., {"size": "L", "color": "blue"}
    price: Money
```

### Validation Strategies

#### 1. **Fail-Fast Validation**

Validate immediately at the boundary:

```python
class ProductService:
    def create_product(self, data: dict) -> Product:
        # Pydantic validates on instantiation
        product = Product(**data)  # Fails immediately if invalid
        
        # Additional business validation
        if self._sku_exists(product.sku):
            raise ValueError(f"SKU {product.sku} already exists")
        
        return self._repository.save(product)
```

#### 2. **Multi-Level Validation**

Different validation at different layers:

```python
# Layer 1: Data structure validation (Pydantic)
class ProductDTO(BaseModel):
    name: str
    price: float = Field(gt=0)

# Layer 2: Business logic validation
class ProductService:
    def validate_product(self, product: ProductDTO) -> List[str]:
        errors = []
        
        if self._is_banned_keyword(product.name):
            errors.append("Product name contains banned keywords")
        
        if product.price > 1_000_000:
            errors.append("Price exceeds maximum allowed")
        
        return errors
```

### Serialization Patterns

#### JSON Serialization

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class Product(BaseModel):
    id: str
    name: str
    created_at: datetime
    metadata: Optional[dict] = None
    
    class Config:
        # Custom JSON encoding
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }

# To JSON
product = Product(id="1", name="Widget", created_at=datetime.now())
json_str = product.json()

# From JSON
product2 = Product.parse_raw(json_str)
```

## 💡 Design Trade-offs

### Dataclasses vs Pydantic

| Feature | Dataclasses | Pydantic |
|---------|-------------|----------|
| **Performance** | Faster | Slightly slower |
| **Validation** | Manual | Automatic |
| **Type Coercion** | No | Yes |
| **JSON Support** | Manual | Built-in |
| **Use Case** | Internal data | External data, APIs |

### When to Use Each

**Use Dataclasses when:**
- Data stays within your application
- Performance is critical
- You want minimal dependencies
- Data structure is the main concern

**Use Pydantic when:**
- Data comes from external sources (APIs, files)
- You need automatic validation
- You want automatic type coercion
- You need JSON serialization

### Validation Trade-offs

#### Strict Validation
✅ Pros: Catches errors early, data quality guaranteed
❌ Cons: More code, slower, less flexible

#### Lenient Validation
✅ Pros: Flexible, faster, easier to change
❌ Cons: Errors propagate, data quality issues

!!! tip "Best Practice"
    Be strict at system boundaries, lenient internally.

## 🎯 Real-World Architecture

Here's how a real product catalog system might be structured:

```python
# domain/models.py - Core domain models
from dataclasses import dataclass
from enum import Enum

class ProductStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"

@dataclass
class Product:
    """Internal domain model."""
    id: str
    name: str
    status: ProductStatus

# api/schemas.py - API request/response models
from pydantic import BaseModel, Field

class ProductCreateRequest(BaseModel):
    """API request to create a product."""
    name: str = Field(..., min_length=1, max_length=200)
    price: float = Field(gt=0)
    
class ProductResponse(BaseModel):
    """API response."""
    id: str
    name: str
    price: float
    status: str
    
    class Config:
        orm_mode = True  # Allow creating from ORM models

# services/product_service.py - Business logic
class ProductService:
    def create_product(self, request: ProductCreateRequest) -> ProductResponse:
        # Convert API model to domain model
        product = Product(
            id=generate_id(),
            name=request.name,
            status=ProductStatus.DRAFT
        )
        
        # Business logic
        self._validate_business_rules(product)
        saved = self._repository.save(product)
        
        # Convert to response
        return ProductResponse.from_orm(saved)
```

## 🔧 Production Libraries vs. Our Implementation

While we implement these concepts from scratch for learning, production systems often use established libraries:

### Data Validation Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[Pydantic](https://docs.pydantic.dev/)** | Validation, serialization, type coercion | API models, configuration, external data |
| **[attrs](https://www.attrs.org/)** | Class boilerplate, validators, converters | Internal models, less overhead than Pydantic |
| **[marshmallow](https://marshmallow.readthedocs.io/)** | Schema validation, (de)serialization | Complex schemas, pre/post processing |
| **[dataclasses-json](https://github.com/lidatong/dataclasses-json)** | JSON serialization for dataclasses | Simple JSON needs with dataclasses |

### What These Libraries Abstract Away

**Pydantic handles:**
```python
# You write:
class Product(BaseModel):
    price: float = Field(gt=0)

# Pydantic provides automatically:
# - Type validation and coercion
# - JSON serialization/deserialization
# - Field validation with custom validators
# - Recursive model validation
# - Error messages and localization
# - Schema generation (OpenAPI/JSON Schema)
```

**attrs handles:**
```python
# You write:
@define
class Product:
    name: str
    price: float = field(validator=validators.gt(0))

# attrs provides:
# - __init__, __repr__, __eq__ methods
# - Validators and converters
# - Frozen (immutable) classes
# - Slots for memory efficiency
# - Evolution (versioning) support
```

### When to Build vs. Use a Library

**Build your own when:**
- ✅ Learning the concepts
- ✅ Extremely simple use case
- ✅ Zero dependencies required
- ✅ Custom behavior not supported by libraries

**Use a library when:**
- ✅ Production code
- ✅ Complex validation rules
- ✅ Need JSON schema generation
- ✅ API development
- ✅ Time to market matters

## 📚 Key Takeaways

1. **Choose the right tool**: Dataclasses for internal data, Pydantic for external data
2. **Validate early**: Catch errors at system boundaries
3. **Use type hints**: They're documentation and enable tooling
4. **Separate concerns**: Different models for different purposes
5. **Make invalid states unrepresentable**: Use types to enforce rules
6. **Leverage libraries**: Don't reinvent the wheel in production

## 🚀 Next Steps

Now that you understand the theory, let's apply it! Head to the [exercises](exercises.md) to build your own product catalog system.

---

!!! quote "Design Principle"
    "Make illegal states unrepresentable." - Yaron Minsky
    
    Use the type system to prevent bugs before they happen.

