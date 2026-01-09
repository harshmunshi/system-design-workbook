# Module 1: Exercises

Time to put your data modeling skills into practice! These exercises progressively build a product catalog system.

## 🎯 Exercise Overview

You'll build components of an e-commerce product catalog:

1. **Exercise 1**: Basic product models with dataclasses
2. **Exercise 2**: Product validation with Pydantic
3. **Exercise 3**: Product variants and complex relationships
4. **Exercise 4**: Complete catalog system with categories

## 📁 Setup

Navigate to the exercises directory:

```bash
cd exercises/module1
```

Each exercise has:
- Starter code with TODOs
- Clear requirements
- Example usage code

## Exercise 1: Basic Product Models

**File**: `exercises/module1/exercise1.py`

### Requirements

Create a product catalog using Python dataclasses. Implement:

1. **Money** value object (immutable)
   - `amount`: float
   - `currency`: str (default "USD")
   - Should be frozen (immutable)

2. **Product** entity
   - `id`: str
   - `name`: str
   - `sku`: str
   - `price`: Money
   - `quantity_available`: int (default 0)
   - `tags`: List[str] (default empty list)
   
3. **ProductRepository** class
   - Store products in memory
   - Methods:
     - `add(product: Product) -> None`
     - `get(product_id: str) -> Optional[Product]`
     - `list_all() -> List[Product]`
     - `find_by_tag(tag: str) -> List[Product]`

### Validation Rules

In `Product.__post_init__`:
- Quantity cannot be negative
- SKU must not be empty
- Tags should be normalized to lowercase

### Example Usage

```python
# Create products
mouse = Product(
    id="1",
    name="Wireless Mouse",
    sku="MOUSE-001",
    price=Money(29.99, "USD"),
    quantity_available=50,
    tags=["electronics", "computer"]
)

# Use repository
repo = ProductRepository()
repo.add(mouse)
product = repo.get("1")
electronics = repo.find_by_tag("electronics")
```

### Run Tests

```bash
pytest tests/module1/test_exercise1.py -v
```

---

## Exercise 2: Product Validation with Pydantic

**File**: `exercises/module1/exercise2.py`

### Requirements

Create validated models for API integration using Pydantic:

1. **ProductCategory** enum
   - ELECTRONICS
   - CLOTHING
   - BOOKS
   - HOME
   - SPORTS

2. **ProductCreateRequest** (Pydantic model)
   - `name`: str (1-200 characters)
   - `description`: Optional[str] (max 1000 characters)
   - `sku`: str (format: XXX-NNNN, e.g., "ELE-1234")
   - `price`: float (must be positive, max 2 decimal places)
   - `category`: ProductCategory
   - `tags`: List[str] (each tag 1-50 chars)
   
3. **ProductResponse** (Pydantic model)
   - `id`: str
   - `name`: str
   - `sku`: str
   - `price`: float
   - `category`: str
   - `created_at`: datetime
   - `is_available`: bool

4. **ProductService** class
   - `create_product(request: ProductCreateRequest) -> ProductResponse`
   - `get_product(product_id: str) -> Optional[ProductResponse]`
   - Should validate SKU uniqueness
   - Generate IDs automatically

### Validation Rules

- SKU format: `^[A-Z]{3}-\d{4}$`
- Name: strip whitespace, not empty after stripping
- Tags: normalize to lowercase, remove duplicates
- Price: positive, max 2 decimal places
- Description: optional, but if provided, not empty after stripping

### Example Usage

```python
service = ProductService()

# Valid request
request = ProductCreateRequest(
    name="Gaming Mouse",
    sku="ELE-1001",
    price=49.99,
    category=ProductCategory.ELECTRONICS,
    tags=["gaming", "computer"]
)

response = service.create_product(request)
print(response.id)  # Auto-generated

# Invalid request raises ValidationError
try:
    invalid = ProductCreateRequest(
        name="",
        sku="invalid",
        price=-10,
        category=ProductCategory.ELECTRONICS
    )
except ValidationError as e:
    print(e.json())
```

### Run Tests

```bash
pytest tests/module1/test_exercise2.py -v
```

---

## Exercise 3: Product Variants

**File**: `exercises/module1/exercise3.py`

### Requirements

Handle products with variants (e.g., T-shirt with different sizes/colors):

1. **ProductVariant** (Pydantic model)
   - `id`: str
   - `product_id`: str
   - `sku`: str (unique)
   - `attributes`: Dict[str, str] (e.g., {"size": "L", "color": "blue"})
   - `price_adjustment`: float (can be negative, positive, or zero)
   - `quantity`: int (non-negative)

2. **ProductWithVariants** (Pydantic model)
   - `id`: str
   - `name`: str
   - `base_price`: float
   - `variants`: List[ProductVariant]
   - Include validator to ensure:
     - All variants belong to this product
     - All variant SKUs are unique
     - At least one variant exists

3. **VariantService** class
   - `create_product_with_variants(data: dict) -> ProductWithVariants`
   - `add_variant(product_id: str, variant_data: dict) -> ProductVariant`
   - `get_variant_price(product_id: str, variant_id: str) -> float`
   - `check_availability(product_id: str, variant_id: str) -> bool`

### Business Logic

- Variant final price = base_price + price_adjustment
- Variant is available if quantity > 0
- All variants must have unique SKUs within a product
- At least one variant must exist for the product to be valid

### Example Usage

```python
service = VariantService()

# Create product with variants
product_data = {
    "id": "prod-1",
    "name": "Cotton T-Shirt",
    "base_price": 19.99,
    "variants": [
        {
            "id": "var-1",
            "product_id": "prod-1",
            "sku": "SHIRT-S-BLU",
            "attributes": {"size": "S", "color": "blue"},
            "price_adjustment": 0.0,
            "quantity": 10
        },
        {
            "id": "var-2",
            "product_id": "prod-1",
            "sku": "SHIRT-L-RED",
            "attributes": {"size": "L", "color": "red"},
            "price_adjustment": 2.0,
            "quantity": 5
        }
    ]
}

product = service.create_product_with_variants(product_data)
price = service.get_variant_price("prod-1", "var-2")  # 21.99
available = service.check_availability("prod-1", "var-1")  # True
```

### Run Tests

```bash
pytest tests/module1/test_exercise3.py -v
```

---

## Exercise 4: Complete Catalog System

**File**: `exercises/module1/exercise4.py`

### Requirements

Build a complete catalog system with hierarchical categories:

1. **Category** (Pydantic model)
   - `id`: str
   - `name`: str
   - `parent_id`: Optional[str]
   - `level`: int (0 for root, 1 for sub-category, etc.)

2. **FullProduct** (Pydantic model)
   - Combines all previous concepts
   - `id`: str
   - `name`: str
   - `description`: str
   - `category_id`: str
   - `base_price`: float
   - `variants`: List[ProductVariant]
   - `created_at`: datetime
   - `updated_at`: datetime
   - `metadata`: Dict[str, Any]

3. **CatalogService** class
   - Category management:
     - `create_category(name: str, parent_id: Optional[str]) -> Category`
     - `get_category_tree(category_id: str) -> List[Category]` (get all subcategories)
   - Product management:
     - `create_product(product_data: dict) -> FullProduct`
     - `update_product(product_id: str, updates: dict) -> FullProduct`
     - `delete_product(product_id: str) -> bool`
   - Queries:
     - `list_products_by_category(category_id: str, include_subcategories: bool) -> List[FullProduct]`
     - `search_products(query: str) -> List[FullProduct]`
     - `get_products_in_price_range(min_price: float, max_price: float) -> List[FullProduct]`

### Business Rules

- Categories form a tree structure (no cycles)
- Cannot delete category if it has products
- Product updates should update `updated_at` timestamp
- Search should look in name, description, and metadata
- Category level is computed automatically based on parent chain

### Example Usage

```python
catalog = CatalogService()

# Create category hierarchy
electronics = catalog.create_category("Electronics", None)
computers = catalog.create_category("Computers", electronics.id)
laptops = catalog.create_category("Laptops", computers.id)

# Create product
product_data = {
    "name": "Gaming Laptop",
    "description": "High-performance gaming laptop",
    "category_id": laptops.id,
    "base_price": 1299.99,
    "variants": [...],
    "metadata": {"brand": "TechBrand", "warranty": "2 years"}
}

product = catalog.create_product(product_data)

# Query products
laptops_list = catalog.list_products_by_category(
    laptops.id,
    include_subcategories=False
)

electronics_list = catalog.list_products_by_category(
    electronics.id,
    include_subcategories=True  # Includes computers and laptops
)

gaming_products = catalog.search_products("gaming")
affordable = catalog.get_products_in_price_range(0, 500)
```

### Run Tests

```bash
pytest tests/module1/test_exercise4.py -v
```

---

## 🎯 Challenge: Extend the System

After completing all exercises, try these extensions:

### Challenge 1: Price History
Track price changes over time:
- Store historical prices with timestamps
- Query price at a specific date
- Calculate price trends

### Challenge 2: Inventory Reservations
Implement reservation system:
- Reserve inventory for pending orders
- Handle reservation expiration
- Deal with race conditions (multiple simultaneous reservations)

### Challenge 3: Product Bundles
Allow creating bundles of products:
- Bundle has its own price (potentially discounted)
- Check if all bundle items are available
- Calculate savings compared to individual prices

### Challenge 4: Multi-Currency Support
Extend to support multiple currencies:
- Store prices in different currencies
- Convert between currencies
- Handle currency-specific formatting

## 📊 Testing Your Solutions

Run all Module 1 tests:

```bash
# All tests
pytest tests/module1/ -v

# With coverage
pytest tests/module1/ --cov=exercises.module1 --cov-report=html

# View coverage report
open htmlcov/index.html
```

## ✅ Checklist

Before moving to the next module, ensure you can:

- [ ] Create dataclasses with proper defaults
- [ ] Use `__post_init__` for validation
- [ ] Create Pydantic models with Field constraints
- [ ] Write custom validators
- [ ] Use root validators for cross-field validation
- [ ] Implement proper type hints
- [ ] Handle serialization to/from JSON
- [ ] Design value objects (immutable types)
- [ ] Create repository patterns
- [ ] Validate business rules

## 🚀 Next Module

Once you've completed these exercises, move on to [Module 2: API Design & Service Communication](../module2/theory.md)!

---

!!! tip "Stuck?"
    - Review the [theory](theory.md) section
    - Check the solution files in `solutions/module1/`
    - Start simple, then refine
    - Experiment with different approaches

