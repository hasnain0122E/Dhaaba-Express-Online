# Milestone 2 Specification — Pydantic Schemas & Data Contracts

**Branch:** `milestone-2`  
**Milestone:** 2 of 7  
**Reference:** `product.md` (Section 8 — Milestone 2), `app/schemas.py`, `app/models.py`, `tests/test_2_schemas.py`

---

## 1. Objective

Define and validate all public Pydantic request, response, filter, stream-event, kitchen, and reporting schemas in `app/schemas.py` so the API enforces strict input rules, protects private fields (password hashes, `available`, `user_id`), and works cleanly with SQLModel ORM objects without touching the database.

---

## 2. Scope

### In Scope (`app/schemas.py`)
Preserve the ready definitions (`OrderStatus`, `FINAL_STATUSES`) and implement all 10 schemas:
1. **Users & Auth:** `UserCreate`, `UserPublic`, `Token`
2. **Menu:** `DishPublic`, `MenuFilter`
3. **Orders & Live Events:** `OrderItemIn`, `OrderCreate`, `OrderItemPublic`, `OrderPublic`, `StatusEvent`
4. **Kitchen & Reports:** `CookStarted`, `SalesReport`

### Out of Scope
- Database queries inside schemas.
- Routers, security/JWT functions, kitchen processing, and application wiring (Milestones 1, 3–7).
- Modifying the provided `tests/test_2_schemas.py` (17 tests).

---

## 3. Functional Requirements

### FR-1: User & Auth Schemas
- **`UserCreate`:**
  - `username: str` — normalized via `@field_validator("username", mode="before")` (for strings: `.strip().lower()`) **before** validating `min_length=3`, `max_length=20`, `pattern=r"^[a-z0-9_]+$"`.
  - `password: str` — `min_length=8`, `max_length=64`.
- **`UserPublic`:**
  - `model_config = ConfigDict(from_attributes=True)`
  - Fields: `id: int`, `username: str`, `role: str`. Must never expose `password` or `password_hash`.
- **`Token`:**
  - Fields: `access_token: str`, `token_type: str = "bearer"`.

### FR-2: Menu Schemas
- **`DishPublic`:**
  - `model_config = ConfigDict(from_attributes=True)`
  - Fields: `id: int`, `name: str`, `price: int`, `spicy: bool`. Must exclude `available`.
- **`MenuFilter`:**
  - `model_config = ConfigDict(extra="forbid")` (reject unknown query parameters).
  - Fields (all optional, default `None`):
    - `max_price: int | None = Field(default=None, ge=1)`
    - `spicy: bool | None = None`
    - `search: str | None = Field(default=None, max_length=30)`

### FR-3: Order & Event Schemas
- **`OrderItemIn`:**
  - `dish_id: int = Field(ge=1)`
  - `quantity: int = Field(default=1, ge=1, le=20)`
  - Keeps Pydantic default `extra="ignore"` so client-submitted bogus price fields cannot crash validation and are ignored by the API.
- **`OrderCreate`:**
  - `items: list[OrderItemIn]` — `Field(min_length=1, max_length=10)`.
  - `@field_validator("items")`: rejects duplicate `dish_id` entries by raising `ValueError` containing the words `"only once"`.
  - `address: str` — `@field_validator("address", mode="before")` strips surrounding whitespace (for strings) before checking `Field(min_length=10, max_length=200)`.
  - `note: str | None = Field(default=None, max_length=200)`.
  - Keeps default `extra="ignore"` so manipulated client fields (e.g. `total`) are ignored.
- **`OrderItemPublic`:**
  - `model_config = ConfigDict(from_attributes=True)`
  - Fields: `dish_id: int`, `dish_name: str`, `quantity: int`, `unit_price: int`, `line_total: int`.
- **`OrderPublic`:**
  - `model_config = ConfigDict(from_attributes=True)`
  - Fields: `id: int`, `status: OrderStatus`, `total: int`, `address: str`, `note: str | None = None`, `delivery_minutes: int | None = None`, `created_at: datetime`, `items: list[OrderItemPublic]`.
  - Must exclude `user_id`.
  - `@computed_field` `@property` `item_count -> int`: returns sum of `item.quantity` across `self.items`.
- **`StatusEvent`:**
  - Fields: `order_id: int`, `status: OrderStatus`, `delivery_minutes: int | None = None`.

### FR-4: Kitchen & Report Schemas
- **`CookStarted`:**
  - Fields: `waiting: int = Field(ge=0)`.
- **`SalesReport`:**
  - Fields: `orders: int`, `by_status: dict[str, int]`, `revenue: int`, `best_seller: str | None = None`.

---

## 4. Acceptance Criteria

1. All 17 provided tests in `tests/test_2_schemas.py` are **RED** before implementation and **GREEN** after implementation.
2. Supplementary contract tests in `tests/test_2_schemas_spec.py` (covering `Token`, `DishPublic`, `CookStarted`, `SalesReport`, and extra bounds) are **RED** before implementation and **GREEN** after implementation.
3. No test requires the FastAPI app or a database connection.
4. No provided test file is modified.
