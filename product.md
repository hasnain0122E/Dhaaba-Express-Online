# Dhaba Express Online --- Product & Project Specification

> **Document type:** Product requirements + technical implementation
> roadmap\
> **Project:** Dhaba Express Online\
> **Primary stack:** Python, FastAPI, Pydantic, SQLModel, SQLite,
> pytest\
> **Implementation plan:** 7 milestones\
> **Acceptance suite:** 67 provided tests\
> **Project mode:** Individual or pair project\
> **Estimated duration in the course brief:** Approximately two weeks

------------------------------------------------------------------------

## 1. Product overview

### 1.1 Product summary

Dhaba Express Online is a restaurant ordering and kitchen-management
application that takes the Dhaba Express restaurant exercise from a
local Python program to a web-based application.

Customers use a ready-made web page to register, log in, browse the
menu, and place orders containing multiple dishes. Restaurant staff log
in with a staff account and start the kitchen process. The kitchen
processes orders in the background, attempts payment through a simulated
payment company, assigns successful orders to a limited number of
stoves, and eventually marks them as delivered.

The customer-facing page receives order-status updates while an order is
being processed. Staff can also view a sales report.

The project is primarily a learning exercise in building a complete API
with FastAPI. The supplied frontend, foundational helper modules, and 67
tests let development focus on the backend features and their
correctness.

### 1.2 The problem

A restaurant needs more than a page that accepts an order. It must also:

-   Identify customers and staff.
-   Validate order contents.
-   Calculate prices using trusted menu data.
-   Prevent customers from accessing other customers' orders.
-   Handle payment failures without stopping unrelated orders.
-   Coordinate a kitchen with only two stoves.
-   Prevent the same order from being processed or cancelled twice.
-   Keep customers informed as order status changes.
-   Report sales using completed deliveries rather than merely placed
    orders.

Dhaba Express Online implements these responsibilities through a
structured FastAPI application.

### 1.3 Product goals

1.  Allow customers to register and authenticate.
2.  Expose a public menu with useful filters.
3.  Allow authenticated customers to place and view their own orders.
4.  Allow customers to cancel an order only while it is still placed.
5.  Allow staff to start kitchen processing.
6.  Simulate payment with retries and controlled failures.
7.  Process orders asynchronously in the background.
8.  Enforce a maximum of two simultaneously occupied stoves.
9.  Provide live order-status updates through Server-Sent Events (SSE).
10. Provide staff with a sales report based on delivered orders.
11. Produce a reliable, documented API whose behavior is verified by the
    supplied tests.

### 1.4 Out of scope for the core project

The following are not part of the required seven milestones:

-   Real payment processing or movement of real money.
-   A new frontend implementation; the project provides a ready web
    page.
-   Dish creation, editing, or image uploads.
-   WebSocket chat.
-   Refresh-token authentication.
-   Docker deployment.
-   Production PostgreSQL migration.
-   Alembic migrations.
-   MCP tools.

These may be implemented as optional extensions after the core project
passes all tests.

------------------------------------------------------------------------

## 2. Users and roles

### 2.1 Customer

A customer can:

-   Register an account.
-   Log in and obtain an access token.
-   View their authenticated identity.
-   Browse the public menu.
-   Place an order with one or more dishes.
-   View their own orders.
-   View an individual order they own.
-   Cancel an order while its status is `placed`.
-   Follow order-status changes through the event stream.

A customer cannot:

-   Access another customer's order.
-   Start kitchen processing.
-   View the staff sales report.
-   Cancel an order after the kitchen has claimed it.

### 2.2 Staff

A staff user is created from environment-based configuration during
application startup.

Staff can:

-   Log in using the staff account.
-   Access staff-protected endpoints.
-   View orders through the permitted order-access rules.
-   Start kitchen processing for waiting orders.
-   View the sales report.

Staff authorization must be enforced on the server. Hiding a button in
the frontend is not authorization.

### 2.3 Public visitor

A visitor who has not logged in can:

-   Check application health.
-   View the public menu and individual menu items.
-   Register an account.
-   Request a login token.

------------------------------------------------------------------------

## 3. Core user journey

### 3.1 Customer journey

1.  The customer opens the supplied web page.
2.  The customer registers or logs in.
3.  The frontend receives an access token.
4.  The customer browses available dishes.
5.  The customer selects one or more dishes and quantities.
6.  The frontend submits the order with the access token.
7.  The API validates the request and calculates the total using
    database prices.
8.  The order is saved with status `placed`.
9.  The customer can view the order and subscribe to its event stream.
10. Staff start kitchen processing.
11. The order moves through payment and kitchen statuses.
12. The frontend displays each status update.
13. The order reaches `delivered`, `failed`, or `cancelled`.

### 3.2 Staff journey

1.  Staff log in using the configured staff account.
2.  Staff open the staff interface.
3.  Staff press **Start cooking**.
4.  The API atomically claims eligible waiting orders.
5.  The API returns an accepted response without waiting for the full
    cooking process.
6.  Background processing attempts payment and manages the two stoves.
7.  Staff can inspect the sales report.

### 3.3 Two-window demonstration

The finished application should be demonstrated using two browser
windows:

-   **Window A:** customer account, placing an order and watching its
    status.
-   **Window B:** staff account, starting the kitchen and viewing the
    sales report.

This demonstrates that customer and staff permissions are separate and
that order updates are visible while processing occurs.

------------------------------------------------------------------------

## 4. Order lifecycle and business rules

### 4.1 Status definitions

  -----------------------------------------------------------------------
  Status                              Meaning
  ----------------------------------- -----------------------------------
  `placed`                            The customer has submitted the
                                      order. It is waiting for the
                                      kitchen to claim it.

  `paying`                            The kitchen has claimed the order
                                      and payment is being attempted.

  `paid`                              Payment succeeded. The order is
                                      waiting for a free stove.

  `cooking`                           The order is currently being
                                      prepared on one of the two stoves.

  `delivered`                         Cooking and delivery processing
                                      completed successfully.

  `failed`                            Payment failed after the allowed
                                      attempts. This order stops; other
                                      orders continue.

  `cancelled`                         The customer cancelled the order
                                      while it was still `placed`.
  -----------------------------------------------------------------------

### 4.2 Expected lifecycle

Successful order:

`placed → paying → paid → cooking → delivered`

Payment failure:

`placed → paying → failed`

Customer cancellation:

`placed → cancelled`

The system must not allow cancellation after the order has been claimed
by the kitchen. A cancellation attempt at that point returns HTTP
`409 Conflict`.

### 4.3 Critical lifecycle rules

1.  Only orders still in `placed` status may be claimed by the kitchen.
2.  Claiming must be performed atomically using one database command or
    conditional update.
3.  Pressing **Start cooking** more than once must not cause the same
    order to be paid or processed twice.
4.  Cancellation must also use a conditional database update so it
    cannot race with kitchen claiming.
5.  If payment fails after three attempts, mark only that order as
    `failed`.
6.  A payment failure must not escape `process_order()` and cancel the
    entire `TaskGroup`.
7.  A successful payment moves the order to `paid`.
8.  A paid order waits until a stove is available.
9.  No more than two dishes/orders may occupy the two stoves at the same
    time, according to the supplied kitchen test's concurrency
    requirement.
10. The order-status stream ends when the order becomes `delivered`,
    `failed`, or `cancelled`.
11. Sales revenue must include only delivered orders.

------------------------------------------------------------------------

## 5. Architecture

### 5.1 High-level architecture

``` text
Ready web page (app/static)
        |
        | HTTP requests with access token
        | SSE connection for live updates
        v
FastAPI application
        |
        +-- Routers
        |     +-- menu
        |     +-- auth
        |     +-- orders
        |     +-- kitchen
        |     +-- reports
        |
        +-- Dependencies
        |     +-- SessionDep
        |     +-- CurrentUser
        |     +-- StaffUser
        |     +-- WeatherClient
        |
        +-- Pydantic schemas
        |
        +-- Services / kitchen processing
        |     +-- Simulated payment
        |     +-- Weather-based delivery estimate
        |     +-- Background processing
        |     +-- Two-stove coordination
        |
        v
SQLModel database (SQLite in the starter project)
        |
        +-- users
        +-- dishes
        +-- orders
```

External service integrations in the learning project:

-   **Pretend payment company:** simulated; no real money moves. It may
    be slow or unavailable.
-   **Open-Meteo weather API:** rain means a 50-minute delivery
    estimate. Normal weather means 30 minutes. If the weather service
    cannot be reached, use 30 minutes so the application can continue.

### 5.2 Request flow

For a normal order:

1.  The browser sends `POST /orders` with an access token and request
    body.
2.  The orders router receives the request.
3.  Authentication dependencies identify the current customer.
4.  Pydantic validates the request.
5.  The route loads requested dishes from the database.
6.  The server checks that every dish exists and is available.
7.  The server calculates the order total from database prices.
8.  SQLModel saves the order.
9.  The API returns the public order representation.

For kitchen processing:

1.  Staff send `POST /kitchen/cook`.
2.  The staff dependency verifies the caller's role.
3.  The application atomically claims waiting orders.
4.  The endpoint schedules background processing.
5.  Payment, cooking, and delivery proceed without keeping the HTTP
    request open.
6.  Each status change is persisted.
7.  The SSE endpoint detects changes and sends them to the browser.

### 5.3 Dependency responsibilities

  -----------------------------------------------------------------------
  Dependency                          Responsibility
  ----------------------------------- -----------------------------------
  `SessionDep`                        Provides a database session to a
                                      request or operation.

  `CurrentUser`                       Resolves the authenticated user
                                      from the access token.

  `StaffUser`                         Ensures the current user has the
                                      staff role.

  `WeatherClient`                     Provides access to the shared
                                      weather HTTP client.
  -----------------------------------------------------------------------

Dependencies should centralize shared behavior rather than repeating
authentication, database-session, or role checks in every route.

------------------------------------------------------------------------

## 6. Project files and responsibilities

The project brief describes 12 files to complete across seven
milestones, alongside ready-provided support modules and the static
frontend.

  -----------------------------------------------------------------------
  File                    Responsibility          Main concepts
  ----------------------- ----------------------- -----------------------
  `config.py`             Read and validate       `pydantic-settings`,
                          environment settings.   configuration

  `database.py`           Configure the engine,   SQLModel, `Session`,
                          initialize tables and   `yield`
                          provide sessions.       

  `main.py`               Create the FastAPI app, FastAPI
                          configure middleware    startup/lifespan,
                          and error handling,     middleware, handlers
                          register routers and    
                          expose health.          

  `schemas.py`            Define request,         Pydantic models,
                          response and filter     validators, fields
                          schemas.                

  `routers/menu.py`       Public menu endpoints   `APIRouter`, query
                          and filtering.          models, response models

  `security.py`           Password hashing,       `pwdlib`, PyJWT, OAuth2
                          verification, JWT       
                          creation and user       
                          dependencies.           

  `routers/auth.py`       Registration, login and OAuth2 form, status
                          current-user endpoint.  codes, dependencies

  `routers/orders.py`     Create, list, read,     Request bodies,
                          cancel orders and       ownership, SSE
                          stream status.          

  `services.py`           Weather and             HTTP client, retries,
                          payment-related service service boundaries
                          behavior.               

  `kitchen.py`            Claim and process       Async functions,
                          orders, coordinate      `TaskGroup`, background
                          stoves and update       processing
                          status.                 

  `routers/kitchen.py`    Staff-only endpoint to  `BackgroundTasks`,
                          start kitchen           authorization
                          processing.             

  `routers/reports.py`    Staff-only sales        `Counter`, aggregation
                          report.                 
  -----------------------------------------------------------------------

### 6.1 Ready-provided parts

The brief identifies these as ready or substantially provided:

-   Models.
-   Error definitions.
-   Logging helpers.
-   Retry helper.
-   Simulated payment-company integration.
-   Static HTML and JavaScript frontend.
-   Kitchen helper functions.
-   Some startup wiring in `main.py`.
-   The supplied tests.

Read these files before implementing dependent features. Do not replace
provided helpers with new implementations without a clear requirement.

### 6.2 Suggested responsibility boundaries

-   Routers should handle HTTP input/output and delegate reusable
    business operations.
-   Schemas should validate and shape data, not perform database
    transactions.
-   Security code should own password and token behavior.
-   Database code should own engine/session setup.
-   Kitchen code should own order-processing coordination.
-   Services should isolate external integrations.
-   Tests should remain the source of truth for the required observable
    behavior.

------------------------------------------------------------------------

## 7. API specification

All endpoints below are part of the required API surface. The finished
`/docs` page should show exactly these endpoints, grouped by tag, and
include an **Authorize** button.

  --------------------------------------------------------------------------------------
  Method        Endpoint                Access          Purpose                Milestone
  ------------- ----------------------- --------------- -------------- -----------------
  `GET`         `/health`               Public          Check whether                  1
                                                        the            
                                                        application is 
                                                        alive.         

  `GET`         `/menu`                 Public          Read available                 3
                                                        dishes with    
                                                        filters.       

  `GET`         `/menu/{dish_id}`       Public          Read one dish.                 3

  `POST`        `/auth/register`        Public          Register a                     4
                                                        customer.      

  `POST`        `/auth/token`           Public          Log in and                     4
                                                        obtain a       
                                                        token.         

  `GET`         `/auth/me`              Authenticated   Return the                     4
                                                        current user.  

  `POST`        `/orders`               Customer        Place an                       5
                                                        order.         

  `GET`         `/orders`               Customer        List the                       5
                                                        caller's       
                                                        orders.        

  `GET`         `/orders/{id}`          Owner or staff  Read an                        5
                                                        individual     
                                                        order.         

  `POST`        `/orders/{id}/cancel`   Owner or staff  Cancel an                      5
                                        route, subject  order that is  
                                        to cancellation still placed.  
                                        rules                          

  `POST`        `/kitchen/cook`         Staff           Claim and                      6
                                                        process        
                                                        waiting        
                                                        orders.        

  `GET`         `/orders/{id}/events`   Owner or staff  Stream                         7
                                                        order-status   
                                                        changes        
                                                        through SSE.   

  `GET`         `/reports/sales`        Staff           Return the                     7
                                                        sales report.  
  --------------------------------------------------------------------------------------

### 7.1 API conventions

-   Use the HTTP method and route paths specified above.
-   Use Pydantic request and response schemas.
-   Use meaningful HTTP status codes.
-   Return `404` for a missing order and for an order the caller is not
    allowed to discover.
-   Return `409` for a duplicate username or an order that can no longer
    be cancelled.
-   Return `400` for an order containing an unknown or unavailable dish.
-   Return `401` for invalid login credentials.
-   Return `403` when an authenticated customer attempts a staff-only
    action.
-   Return `202 Accepted` from the kitchen start endpoint.
-   Do not leak passwords, password hashes, secret keys, or internal
    implementation details in public responses.

------------------------------------------------------------------------

# 8. Milestone roadmap

## Milestone 1 --- Settings, database and application startup

**Objective:** Make the application start reliably, load environment
configuration, initialize its database tables and answer the health
endpoint.

### Required work

#### 1. Environment configuration

-   Copy `.env.example` to `.env`.
-   Generate a unique secret key.
-   Configure the settings in `config.py` using the project's settings
    approach.
-   Read configuration from environment variables.
-   Keep secrets out of source control.

Generate a secret key with:

``` bash
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

On Windows, copy the example file with:

``` powershell
copy .env.example .env
```

#### 2. Database setup

Implement the required database behavior in `database.py`:

-   Configure the SQLModel engine using the configured database URL.
-   Implement `init_db()`.
-   Ensure the parent directory of a SQLite database file exists before
    connecting/creating tables.
-   Create tables through `SQLModel.metadata.create_all(engine)`.
-   Seed the menu from the provided `MENU` data only when the dish table
    is empty.
-   Avoid inserting the same starter menu on every application startup.
-   Implement `get_session()` as a generator that yields a session and
    closes it correctly.

#### 3. Application setup

Complete the required parts of `main.py`:

-   Create/configure the FastAPI application.
-   Add the required middleware.
-   Register the error handler.
-   Expose `GET /health`.
-   Include the routers with the correct tags and prefixes as milestones
    are completed.
-   Preserve the provided lifespan/startup wiring, including database
    initialization and staff-account setup.

The starter brief shows startup dependencies similar to:

``` python
app = FastAPI(dependencies=[
    Depends(init_db, scope="lifespan"),
    Depends(ensure_staff_account, scope="lifespan"),
])
```

Treat the starter project's actual code and installed FastAPI version as
authoritative when integrating this pattern.

### Milestone 1 rules

1.  Do not hardcode secrets in Python files.
2.  Do not commit `.env`.
3.  Do not create a new database engine for each request.
4.  Do not leave database sessions open.
5.  Do not seed duplicate menu rows on every restart.
6.  Do not move database initialization into individual endpoint
    functions.
7.  Do not implement future business logic in this milestone.
8.  Keep the health endpoint simple and independent of authentication.
9.  Preserve existing ready-provided models and startup helpers.
10. Verify that the application starts and `/docs` is reachable.

### Acceptance criteria

-   [ ] `.env` is configured locally.
-   [ ] `config.py` loads settings.
-   [ ] Database engine is created correctly.
-   [ ] `init_db()` creates tables.
-   [ ] Starter menu is inserted only when needed.
-   [ ] `get_session()` yields and closes sessions correctly.
-   [ ] Middleware and error handling are configured.
-   [ ] `GET /health` responds successfully.
-   [ ] Application starts with the documented command.
-   [ ] `uv run pytest tests/test_1_setup.py` passes.

**Milestone test command:**

``` bash
uv run pytest tests/test_1_setup.py -x
```

**Done means:** The setup test passes and the application can start with
its environment and database initialized.

------------------------------------------------------------------------

## Milestone 2 --- Pydantic schemas

**Objective:** Define and validate the public data contracts used by the
API.

This milestone can be implemented in parallel with Milestone 1 because
its tests do not require the application or database.

### Required work

Implement the schemas in `schemas.py`.

#### 1. User schemas

Implement the user creation and public-user schemas required by the
starter models and tests.

`UserCreate` must:

-   Normalize the username to lowercase.
-   Strip surrounding whitespace before applying the username pattern.
-   Validate the resulting username.
-   Validate the password according to the provided project constraints.
-   Avoid returning a password in public response data.

#### 2. Order item input

The order-item input schema must validate the dish identifier and
quantity according to the starter project's defined constraints.

#### 3. Order creation

`OrderCreate` must:

-   Accept between 1 and 10 items.
-   Accept an address between 10 and 200 characters.
-   Strip surrounding whitespace from the address.
-   Accept an optional note up to 200 characters.
-   Reject a repeated `dish_id` within the same order.
-   Reject invalid input through Pydantic validation.

The brief illustrates the address and item-count constraints:

``` python
class OrderCreate(BaseModel):
    items: Annotated[list[OrderItemIn],
                     Field(min_length=1, max_length=10)]
    address: Annotated[str, Field(min_length=10, max_length=200)]
    note: Annotated[str | None, Field(max_length=200)] = None
```

Implement the `no_repeated_dishes` validator so that one dish cannot
appear twice as separate entries. Customers should express multiple
units through the item's quantity.

#### 4. Public order schema

`OrderPublic` must:

-   Represent the public order fields.
-   Read values from SQLModel/table objects using
    `ConfigDict(from_attributes=True)` where required.
-   Include the computed `item_count`.
-   Avoid exposing internal/private fields that are not part of the
    public contract.

#### 5. Menu filters

`MenuFilter` must:

-   Define the supported menu filters.
-   Reject unknown filter parameters.
-   Validate filter values.
-   Support the filters used by the menu endpoint, including price,
    spicy and search.

#### 6. Remaining schemas

Implement all additional request/response schemas required by the
supplied tests and API, including token, kitchen-start and sales-report
representations.

### Milestone 2 rules

1.  Schemas validate and serialize data; they should not query the
    database.
2.  Do not trust client-provided fields that the server must calculate.
3.  Use field constraints for length and numeric limits.
4.  Use field validators for transformations and cross-field validation.
5.  Strip and normalize values before validating rules that depend on
    normalized values.
6.  Use `ConfigDict(from_attributes=True)` for schemas that validate
    from table/model objects.
7.  Do not expose password hashes or secrets in response schemas.
8.  Do not silently accept unknown menu-filter parameters.
9.  Keep validation errors clear and deterministic.
10. Do not weaken constraints merely to make a test pass.

### Acceptance criteria

-   [ ] Username normalization occurs before pattern validation.
-   [ ] Order item count is limited to 1--10.
-   [ ] Address is stripped and length-validated.
-   [ ] Optional note has the required maximum length.
-   [ ] Duplicate dish IDs are rejected.
-   [ ] `OrderPublic` supports model/table object input.
-   [ ] `item_count` is included correctly.
-   [ ] Unknown menu filters are rejected.
-   [ ] All other schemas match the project contract.
-   [ ] `uv run pytest tests/test_2_schemas.py` passes.

**Milestone test command:**

``` bash
uv run pytest tests/test_2_schemas.py -x
```

**Done means:** The schema tests pass without requiring a running API or
database.

------------------------------------------------------------------------

## Milestone 3 --- Public menu

**Objective:** Implement public menu-reading endpoints with filtering
and correct response models.

### Required work

#### 1. Router setup

Create/configure the menu router in `routers/menu.py`:

-   Prefix: `/menu`
-   Tag: `menu`

#### 2. List menu

Implement:

`GET /menu`

Requirements:

-   Anyone may access it.
-   Accept the `MenuFilter` schema through query parameters using the
    project's required `Annotated`/`Query` pattern.
-   Return only dishes where `available` is true.
-   Apply each filter only when that filter has been provided.
-   Support the filters defined by the project schema, including:
    -   Maximum price.
    -   Spicy-only filtering.
    -   Case-insensitive name search.
-   Sort results by dish name.
-   Use `list[DishPublic]` or the exact required response model.

The brief illustrates this query pattern:

``` python
@router.get("")
def read_menu(
    filters: Annotated[MenuFilter, Query()],
    session: SessionDep
) -> list[DishPublic]:
    query = select(Dish).where(Dish.available == True)

    if filters.max_price is not None:
        query = query.where(Dish.price <= filters.max_price)

    # Add the remaining supported filters.

    return session.exec(query.order_by(Dish.name)).all()
```

Use SQL expressions for database filtering. For case-insensitive search,
the brief points to:

``` python
col(Dish.name).icontains(text)
```

#### 3. Read one dish

Implement:

`GET /menu/{dish_id}`

Requirements:

-   Validate `dish_id` with a minimum value of 1 using the appropriate
    path constraint.
-   Return the requested public dish representation.
-   Return `404` when the dish does not exist.
-   Ensure the public response does not expose the internal `available`
    field.

### Milestone 3 rules

1.  Menu reading must remain public; do not require login.
2.  Never return unavailable dishes from the list endpoint.
3.  Do not implement filtering by loading every dish and filtering in
    Python when the filter can be expressed in SQL.
4.  Apply only filters that are present.
5.  Search should ignore letter case.
6.  Sort menu results by dish name.
7.  Validate path identifiers.
8.  Return a proper `404` for a missing dish.
9.  Use response schemas to control exposed fields.
10. Do not add menu-writing endpoints to the core milestone.

### Acceptance criteria

-   [ ] Menu router uses the correct prefix and tag.
-   [ ] `GET /menu` is public.
-   [ ] Only available dishes are returned.
-   [ ] Maximum-price filter works.
-   [ ] Spicy filter works.
-   [ ] Case-insensitive name search works.
-   [ ] Results are ordered by name.
-   [ ] `GET /menu/{dish_id}` validates the path ID.
-   [ ] Missing dish returns `404`.
-   [ ] Public dish response hides `available`.
-   [ ] `uv run pytest tests/test_3_menu.py` passes.

**Milestone test command:**

``` bash
uv run pytest tests/test_3_menu.py -x
```

**Done means:** Both menu endpoints behave correctly for normal,
filtered and missing-dish requests.

------------------------------------------------------------------------

## Milestone 4 --- Accounts and authentication

**Objective:** Implement customer registration, password security, JWT
login and role-based access control.

### Required work

#### 1. Password hashing

In `security.py`:

-   Use `pwdlib` for password hashing and verification.
-   Hash passwords before saving users.
-   Verify supplied passwords against stored hashes.
-   Never store plaintext passwords.
-   Never return password hashes in public schemas.

#### 2. Dummy hash

Create/use `DUMMY_HASH` as specified by the starter project.

Authentication must verify the dummy hash when the username does not
exist. This helps keep the password-verification work similar for
existing and nonexistent usernames, reducing a username-enumeration
timing signal.

#### 3. Authentication function

Implement the required `authenticate()` behavior:

1.  Normalize the username consistently.
2.  Find the user.
3.  If no user exists, verify against `DUMMY_HASH` and return `None`.
4.  If the user exists but the password is wrong, return `None`.
5.  If both credentials are correct, return the user.

#### 4. JWT access token

Implement:

-   `create_access_token()`
-   Token signing using the configured secret and algorithm.
-   Expiration handling.
-   Token decoding and validation.
-   Current-user resolution through the token.

Expired or invalid tokens must not authenticate a user.

#### 5. Current-user and staff dependencies

Implement:

-   `get_current_user()`
-   `CurrentUser`
-   `require_staff` / `StaffUser`

The current-user dependency must resolve the caller from a valid access
token.

The staff dependency must reject a normal customer with `403 Forbidden`.

#### 6. Authentication router

Create/configure `routers/auth.py` with:

**`POST /auth/register`**

-   Public customer registration.
-   Normalize username.
-   Hash password.
-   Save the new user.
-   Return the expected public user representation.
-   Return `409 Conflict` if the username is already taken.

**`POST /auth/token`**

-   Use `OAuth2PasswordRequestForm` through dependency injection.
-   Authenticate the credentials.
-   Return the token schema on success.
-   Return `401 Unauthorized` with the expected message for incorrect
    credentials: `Incorrect username or password`.

**`GET /auth/me`**

-   Require an authenticated user.
-   Return the current user's public representation.

#### 7. Staff account

The staff account is configured through environment variables and
ensured during application startup by the provided startup helper.
Preserve that behavior.

### Milestone 4 rules

1.  Never store plaintext passwords.
2.  Never put the secret key in source code.
3.  Never return a password or password hash.
4.  Use the configured password-hashing library.
5.  Verify the dummy hash for nonexistent usernames.
6.  Return the same general invalid-credentials response for unknown
    users and wrong passwords.
7.  Validate JWT signatures and expiration.
8.  Do not trust a user ID or role supplied by the frontend.
9.  Derive identity and role from the verified token/database user.
10. A customer must receive `403` for staff-only functionality.
11. Duplicate usernames must return `409`.
12. Do not expose sensitive token-decoding errors to clients.
13. Preserve the staff account's environment-driven setup.

### Acceptance criteria

-   [ ] Passwords are hashed using `pwdlib`.
-   [ ] Password verification works.
-   [ ] Dummy hash is used for an unknown username.
-   [ ] `authenticate()` returns the correct user or `None`.
-   [ ] JWT tokens are created and validated.
-   [ ] Expired tokens are rejected.
-   [ ] Current-user dependency works.
-   [ ] Staff dependency rejects customers with `403`.
-   [ ] Registration works.
-   [ ] Duplicate registration returns `409`.
-   [ ] Login works with OAuth2 form data.
-   [ ] Incorrect login returns `401` and the required message.
-   [ ] `/auth/me` returns the authenticated user's public data.
-   [ ] SQL injection-style username input is safely handled by
    parameterized ORM queries.
-   [ ] `uv run pytest tests/test_4_auth.py` passes.

**Milestone test command:**

``` bash
uv run pytest tests/test_4_auth.py -x
```

**Done means:** Registration and login work, tokens are validated, and
customer/staff permissions are enforced by the backend.

------------------------------------------------------------------------

## Milestone 5 --- Customer orders

**Objective:** Let authenticated customers place orders, list their own
orders, retrieve an individual order and cancel it while cancellation is
still permitted.

### Required work

#### 1. Create an order

Implement:

`POST /orders`

Requirements:

-   Require an authenticated customer.
-   Validate the request using `OrderCreate`.
-   Load all requested dishes in **one database query**.
-   Verify every requested dish exists.
-   Verify every requested dish is available.
-   If any dish is unknown or sold out, raise the project's `BadOrder`
    error and return `400`.
-   Calculate prices from the database, never from client-submitted
    prices.
-   Save a snapshot of the dish name and price in the order item if that
    is how the supplied models represent order history.
-   Calculate the order total on the server.
-   Save the order with status `placed`.
-   Return the required public order response and creation status.

The customer must not be able to change the price by submitting a
manipulated price value.

#### 2. List orders

Implement:

`GET /orders`

Requirements:

-   Require an authenticated customer.
-   Return only the caller's orders.
-   Sort newest first.
-   Support the required `limit`, `offset`, and `status` filters.
-   Do not return other customers' orders.

#### 3. Get an individual order

Implement:

`GET /orders/{order_id}`

Create/use the shared owned-order dependency:

-   Validate the ID with a minimum value of 1.
-   Load the order.
-   Return the order if it belongs to the current user.
-   Permit staff access.
-   Raise the project's `OrderNotFound` error if it does not exist or
    belongs to someone else.

The project intentionally uses `404` rather than `403` for another
customer's order so the API does not reveal that the order exists.

The brief illustrates:

``` python
def get_owned_order(
    order_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    session: SessionDep
) -> Order:
    order = session.get(Order, order_id)

    if order is None or (
        order.user_id != user.id and user.role != "staff"
    ):
        raise OrderNotFound()

    return order
```

Use the actual project types and error classes when implementing.

#### 4. Cancel an order

Implement:

`POST /orders/{order_id}/cancel`

Requirements:

-   Only the owner or staff may access the order route, according to the
    project's ownership dependency.
-   Cancellation succeeds only if the current status is `placed`.
-   Use one conditional database update that checks the existing status.
-   If the order has already been claimed or otherwise changed, return
    `409 Conflict`.
-   Do not implement cancellation as a separate read-then-write sequence
    that can race with kitchen claiming.

### Milestone 5 rules

1.  Never trust a price sent by the frontend.
2.  Load all requested dishes in one database query.
3.  Reject unknown dishes.
4.  Reject unavailable/sold-out dishes.
5.  Fail the whole order if any requested dish is invalid.
6.  Calculate totals on the server using database prices.
7.  Save the authenticated user's ID as the order owner.
8.  Customers can list only their own orders.
9.  Orders must be newest first.
10. Apply pagination and status filtering as specified.
11. Return `404` for missing and non-owned orders.
12. Do not reveal another customer's order through a `403` response.
13. Cancellation is permitted only while status is `placed`.
14. Claiming and cancellation must be race-safe through conditional
    database operations.
15. Do not add payment or cooking logic to the order-creation endpoint.

### Acceptance criteria

-   [ ] Customer can place a valid multi-item order.
-   [ ] All dishes are loaded in one query.
-   [ ] Unknown dish returns `400`.
-   [ ] Unavailable dish returns `400`.
-   [ ] Client-supplied price cannot affect the total.
-   [ ] Order total uses database prices.
-   [ ] New order starts as `placed`.
-   [ ] Customer can list their own orders.
-   [ ] Orders are newest first.
-   [ ] `limit`, `offset`, and `status` work.
-   [ ] Customer cannot see another customer's order.
-   [ ] Staff can access an individual order.
-   [ ] Missing/non-owned order returns `404`.
-   [ ] Placed order can be cancelled.
-   [ ] Non-placed order cancellation returns `409`.
-   [ ] Cancellation is implemented as a conditional update.
-   [ ] `uv run pytest tests/test_5_orders.py` passes.

**Milestone test command:**

``` bash
uv run pytest tests/test_5_orders.py -x
```

**Done means:** Customers can safely place and manage their own orders,
with server-controlled pricing and race-safe cancellation.

------------------------------------------------------------------------

## Milestone 6 --- Payment, weather and kitchen processing

**Objective:** Build the asynchronous kitchen workflow that claims
orders, attempts payment, coordinates two stoves and updates orders
through delivery.

### Required work

#### 1. Shared weather client

-   Create one shared weather HTTP client through the application's
    lifespan.
-   Inject it through `WeatherClient`.
-   Close it correctly when the application shuts down.
-   Avoid creating a new shared client for every request.

#### 2. Delivery estimate

Implement `delivery_minutes()`:

-   Rain: 50 minutes.
-   Normal/non-rain conditions: 30 minutes.
-   Weather API failure/unavailability: 30 minutes.

The weather integration must be non-blocking to the product journey:
failure of the weather service must not prevent an order from being
processed.

#### 3. Payment attempts

Implement/use `take_payment()`:

-   Use the provided simulated payment-company integration.
-   Respect the maximum payment time of two seconds specified in the
    brief.
-   Use the provided `@retry` helper.
-   Make at most three attempts, according to the starter helper's
    configured retry behavior.
-   Treat payment as simulated. No real money is transferred.

#### 4. Atomically claim waiting orders

Use the ready `claim_waiting_orders()` helper.

It must claim only orders that are still `placed` and move them to
`paying` using one atomic database command/conditional update.

This prevents two staff clicks or overlapping kitchen requests from
processing the same order twice.

#### 5. Process one order

Implement `process_order()`:

1.  Attempt payment.
2.  If payment fails after retries, set the order status to `failed`.
3.  Return normally after handling the failure.
4.  If payment succeeds, set the status to `paid`.
5.  Wait for a free stove.
6.  Acquire one of the two stove slots.
7.  Set the status to `cooking`.
8.  Simulate the cooking process using the project's configured timing.
9.  Release the stove when cooking is complete.
10. Set the order status to `delivered` and persist the required
    delivery information.

The project brief specifically requires that `PaymentFailed` be caught
inside `process_order()`. If it escapes into the `TaskGroup`, sibling
order tasks may be cancelled.

#### 6. Process all claimed orders

Implement `process_all()`:

-   Use one `TaskGroup` for the claimed orders.
-   Coordinate exactly two stove slots.
-   Ensure no more than two orders/dishes are cooking simultaneously
    according to the supplied concurrency test.
-   Allow orders to progress concurrently where the stove limit permits.
-   Ensure each order's payment failure is isolated from other orders.

#### 7. Staff kitchen endpoint

Implement:

`POST /kitchen/cook`

Requirements:

-   Require `StaffUser`.
-   Call `claim_waiting_orders()`.
-   Schedule `process_all()` using `BackgroundTasks`.
-   Return HTTP `202 Accepted`.
-   Return the `CookStarted` schema with the number of claimed/waiting
    orders.
-   Return promptly; do not wait for all cooking to finish before
    responding.

The brief illustrates:

``` python
@router.post("/cook", status_code=status.HTTP_202_ACCEPTED)
def start_cooking(
    staff: StaffUser,
    client: WeatherClient,
    background_tasks: BackgroundTasks
) -> CookStarted:
    claimed = claim_waiting_orders()

    if claimed:
        background_tasks.add_task(process_all, claimed, client)

    return CookStarted(waiting=len(claimed))
```

Adapt arguments and dependency declarations to the starter project's
actual helper signatures.

### Milestone 6 rules

1.  Do not perform the full cooking workflow inside the HTTP request.
2.  The kitchen endpoint must return `202 Accepted`.
3.  Only staff can start cooking.
4.  Claim orders atomically; never use a vulnerable read-then-update
    claim.
5.  Never process the same order twice.
6.  Keep one shared weather client in the application lifespan.
7.  Weather failure must fall back to 30 minutes.
8.  Rain must produce a 50-minute estimate.
9.  Payment must use the provided simulated integration.
10. Respect the two-second payment time limit and retry helper.
11. Do not exceed three payment attempts.
12. Catch `PaymentFailed` inside `process_order()`.
13. A failed payment must fail only its own order.
14. Use one `TaskGroup` for the batch.
15. Never exceed two occupied stoves.
16. Release a stove reliably when cooking finishes or errors.
17. Persist every required status transition.
18. Do not let one order's failure cancel unrelated orders.
19. Do not introduce real payment credentials or real payment
    transactions.

### Acceptance criteria

-   [ ] One shared weather client is provided through lifespan.
-   [ ] Client lifecycle is closed correctly.
-   [ ] Rain returns 50 minutes.
-   [ ] Normal weather returns 30 minutes.
-   [ ] Weather failure returns 30 minutes.
-   [ ] Payment attempts use the retry helper.
-   [ ] Payment is limited to the specified time.
-   [ ] No more than three payment attempts occur.
-   [ ] Orders are atomically claimed.
-   [ ] Claimed orders move to `paying`.
-   [ ] Failed payment moves only that order to `failed`.
-   [ ] Successful payment moves order to `paid`.
-   [ ] Cooking moves order to `cooking`.
-   [ ] Cooking completion moves order to `delivered`.
-   [ ] Stove concurrency never exceeds two.
-   [ ] Staff-only access is enforced.
-   [ ] Endpoint returns `202 Accepted`.
-   [ ] Background processing is scheduled.
-   [ ] `uv run pytest tests/test_6_kitchen.py` passes.

**Milestone test command:**

``` bash
uv run pytest tests/test_6_kitchen.py -x
```

**Done means:** Staff can start a safe background kitchen workflow,
payment failures are isolated, and the two-stove limit is respected.

------------------------------------------------------------------------

## Milestone 7 --- Live order status and sales report

**Objective:** Complete the customer experience with a live status
stream and give staff a reliable sales report.

### Required work

#### 1. Server-Sent Events endpoint

Implement:

`GET /orders/{order_id}/events`

Requirements:

-   Require the order owner or staff through the shared ownership
    dependency.
-   Use Server-Sent Events (SSE).
-   Send each observed order-status change in order.
-   Use `current_status()` as provided by the project.
-   `current_status()` must use a fresh database session each time it
    checks the status.
-   Polling every half second is the simple strategy described in the
    brief and works across multiple application servers.
-   Stop the stream after `delivered`, `failed`, or `cancelled`.
-   Ensure the stream does not remain open after a terminal state.

The frontend uses this stream to update the order without requiring the
customer to refresh the page manually.

#### 2. Sales report

Implement:

`GET /reports/sales`

Requirements:

-   Require staff access.
-   Count revenue only from orders whose status is `delivered`.
-   Count delivered orders.
-   Build `by_status` counts for the order statuses.
-   Calculate total revenue.
-   Count sold quantities by dish name.
-   Determine the best-selling dish from the sold quantities.
-   Use `collections.Counter` for the dish-quantity aggregation as shown
    in the brief.
-   Return the required `SalesReport` schema.

The brief's example begins with:

``` python
orders = session.exec(select(Order)).all()
delivered = [o for o in orders if o.status == "delivered"]

sold = Counter()
for order in delivered:
    for item in order.items:
        sold[item.dish_name] += item.quantity
```

Complete the report fields according to the supplied `SalesReport`
schema and tests.

#### 3. End-to-end verification

Open the supplied frontend and complete a full order journey:

1.  Register a customer.
2.  Log in.
3.  Browse the menu.
4.  Place an order.
5.  Log in as staff in a second browser window.
6.  Start cooking.
7.  Observe live status changes in the customer window.
8.  Confirm the order reaches a terminal status.
9.  Open the staff sales report.
10. Verify that revenue includes delivered orders only.

### Milestone 7 rules

1.  Use SSE for the required live-status feature; do not replace it with
    WebSockets.
2.  Authenticate the event-stream request.
3.  Enforce order ownership or staff access.
4.  Do not leak events from another customer's order.
5.  Send status changes in the correct order.
6.  Use a fresh database session for each `current_status()` check.
7.  Stop the stream at `delivered`, `failed`, or `cancelled`.
8.  Avoid holding a long-lived database session open for the entire
    stream.
9.  Sales report must be staff-only.
10. Count revenue only from delivered orders.
11. Do not count placed, paying, paid, cooking, failed or cancelled
    orders as revenue.
12. Aggregate sold quantities from delivered order items.
13. Derive best seller from the actual aggregated quantities.
14. Follow the response schema defined by the project.
15. Verify the complete frontend workflow, not just isolated endpoint
    responses.

### Acceptance criteria

-   [ ] SSE endpoint is implemented.
-   [ ] Owner/staff authorization is enforced.
-   [ ] Status changes are sent in order.
-   [ ] Fresh session is used for each status check.
-   [ ] Stream stops on delivered.
-   [ ] Stream stops on failed.
-   [ ] Stream stops on cancelled.
-   [ ] Sales endpoint is staff-only.
-   [ ] Delivered orders are counted.
-   [ ] `by_status` is correct.
-   [ ] Revenue includes delivered orders only.
-   [ ] Dish quantities are aggregated correctly.
-   [ ] Best seller is calculated correctly.
-   [ ] `SalesReport` response matches the schema.
-   [ ] Customer and staff two-window workflow works.
-   [ ] `uv run pytest` passes all 67 tests.

**Milestone test command:**

``` bash
uv run pytest
```

**Done means:** The complete application passes all 67 tests and a
customer can watch an order move through the kitchen while staff can
view accurate delivered-sales data.

------------------------------------------------------------------------

# 9. Global engineering rules

These rules apply to every milestone.

## 9.1 Follow the existing project structure

-   Read the relevant starter files before editing them.
-   Follow existing naming, imports, models, error classes and helper
    signatures.
-   Do not replace the supplied architecture with a different framework
    or database layer.
-   Do not duplicate functionality already provided by helper modules.
-   Keep each feature in its designated file and layer.

## 9.2 Work milestone by milestone

-   Complete one milestone before moving to the next, except Milestones
    1 and 2 may be worked on in parallel.
-   Read the milestone requirements and relevant tests before
    implementation.
-   Implement only the current milestone's scope.
-   Run that milestone's test file before proceeding.
-   Do not hide, skip, delete or weaken tests.
-   Do not make unrelated refactors while fixing a failing test.

## 9.3 Test-driven implementation loop

For every milestone:

1.  Read the relevant test file.
2.  Identify the expected inputs, outputs, status codes and edge cases.
3.  Inspect the implementation TODOs and relevant starter helpers.
4.  Implement one small behavior at a time.
5.  Run the milestone test with `-x` to stop at the first failure.
6.  Read the assertion and traceback carefully.
7.  Fix the underlying behavior, not the test.
8.  Rerun the failing test.
9.  Rerun the full milestone test file.
10. Once green, run the previously completed milestone tests when shared
    code has changed.

Recommended command:

``` bash
uv run pytest tests/test_<milestone>_<name>.py -x
```

Run the complete suite:

``` bash
uv run pytest
```

The tests use their own database, a fake weather API and a simulated
payment company. A failure in a later milestone before that milestone is
implemented is expected; work through the milestones in order.

## 9.4 Understand before writing

-   Be able to explain every line of code you add.
-   Do not paste code from an AI assistant without understanding it.
-   For every dependency, validator, query, status code and async
    primitive, understand why it is needed.
-   Use official documentation linked by the course when a concept is
    unclear.
-   Prefer a small, readable implementation over clever or unnecessarily
    abstract code.
-   Do not claim a milestone is complete just because the application
    starts; its tests must pass.

## 9.5 API correctness

-   Use the specified methods, paths, request schemas and response
    schemas.
-   Return the expected HTTP status codes.
-   Keep public responses free of internal fields and secrets.
-   Validate all untrusted request input.
-   Use FastAPI dependencies for shared request-level concerns.
-   Keep error behavior consistent with the supplied error classes.

## 9.6 Database correctness

-   Use SQLModel/SQLAlchemy expressions rather than manually
    concatenating user input into SQL.
-   Use database queries for filtering and aggregation where
    appropriate.
-   Use conditional updates for state transitions that can race.
-   Commit changes at the correct transaction boundary.
-   Close sessions reliably.
-   Never trust client-supplied totals or prices.
-   Avoid duplicate initialization and seeding.

## 9.7 Security

-   Keep `.env` out of Git.
-   Keep secret keys and credentials out of source files and logs.
-   Hash passwords.
-   Validate JWT signatures and expiration.
-   Derive the caller's identity from the validated token.
-   Enforce roles on the backend.
-   Enforce order ownership on every order-specific endpoint.
-   Use `404` for another customer's order as required by this project.
-   Do not expose password hashes, access tokens or sensitive
    configuration.

## 9.8 Async and concurrency

-   Keep slow kitchen work out of the HTTP response path.
-   Use the project's background-processing approach.
-   Use the required `TaskGroup`.
-   Catch per-order payment failure inside the per-order processor.
-   Coordinate exactly two stoves.
-   Make order claiming and cancellation atomic.
-   Ensure resources such as stove slots and HTTP clients are released
    correctly.

## 9.9 Change control

Before changing a file:

-   Identify which milestone owns it.
-   Check whether another milestone already depends on it.
-   Check the starter implementation and tests.
-   Make the smallest change that satisfies the requirement.

After changing shared code:

-   Rerun the current milestone tests.
-   Rerun relevant earlier milestone tests.
-   Run the full suite before final delivery.

Do not add optional features until all 67 core tests pass.

------------------------------------------------------------------------

# 10. Testing and debugging strategy

## 10.1 Test commands

Run one milestone at a time:

``` bash
uv run pytest tests/test_1_setup.py -x
uv run pytest tests/test_2_schemas.py -x
uv run pytest tests/test_3_menu.py -x
uv run pytest tests/test_4_auth.py -x
uv run pytest tests/test_5_orders.py -x
uv run pytest tests/test_6_kitchen.py -x
```

Milestone 7 is verified by the complete suite:

``` bash
uv run pytest
```

Run tests without `-x` when you want to inspect all failures in the
selected suite.

## 10.2 Debugging procedure

When a test fails:

1.  Read the final lines of the traceback first.
2.  Identify the expected value and actual value.
3.  Identify whether the failure is validation, routing, authentication,
    database, concurrency or serialization related.
4.  Inspect the test's setup and request payload.
5.  Inspect the implementation responsible for that behavior.
6.  Fix one root cause.
7.  Rerun the failing test.
8.  Rerun the milestone suite.

Example failure described by the project:

-   A test submits a price of 1 rupee for a dish whose database price is
    higher.
-   If the API returns a total based on 1 rupee, the implementation is
    trusting the client.
-   Correct behavior is to ignore the submitted price and calculate the
    total from the database.

## 10.3 Important test scenarios

The provided suite covers the core project requirements. Pay particular
attention to:

-   Username normalization and schema validation.
-   Duplicate dish prevention.
-   Unknown menu filter rejection.
-   Unavailable dishes not appearing in the menu.
-   Duplicate username registration.
-   Wrong and expired credentials/tokens.
-   SQL injection-style username input.
-   Customer versus staff authorization.
-   Ownership isolation for orders.
-   Client price manipulation.
-   Conditional cancellation.
-   Atomic kitchen claiming.
-   Payment retries and isolated payment failure.
-   Two-stove concurrency.
-   Weather fallback behavior.
-   SSE status changes from another thread.
-   Sales calculations using delivered orders only.

Do not assume the test list above replaces reading the actual test
files.

------------------------------------------------------------------------

# 11. Documentation and learning references

Use the official documentation links associated with each concept in the
project presentation.

  -----------------------------------------------------------------------------------------------------------------------
  Topic                   Recommended resource                                                    Use it for
  ----------------------- ----------------------------------------------------------------------- -----------------------
  FastAPI                 [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)              Routes, dependencies,
                                                                                                  request/response
                                                                                                  behavior

  Advanced FastAPI        [Advanced User Guide](https://fastapi.tiangolo.com/advanced/)           Lifespan, middleware,
                                                                                                  background tasks,
                                                                                                  SSE-related patterns

  Pydantic                [Pydantic Concepts](https://docs.pydantic.dev/latest/concepts/)         Models, fields,
                                                                                                  validators and
                                                                                                  serialization

  SQLModel                [SQLModel Tutorial](https://sqlmodel.tiangolo.com/tutorial/)            Tables, sessions,
                                                                                                  queries and
                                                                                                  relationships

  Security                [OAuth2 with                                                            Password hashing and
                          JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)        token authentication

  API security            [OWASP API Security Top 10](https://owasp.org/API-Security/)            Common API security
                                                                                                  risks

  FastAPI versions        [Release Notes](https://fastapi.tiangolo.com/release-notes/)            Version changes and
                                                                                                  compatibility

  HTTP                    [MDN HTTP                                                               Methods, status codes
                          Overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)   and request/response
                                                                                                  behavior

  Pytest                  [pytest Documentation](https://docs.pytest.org/)                        Running and
                                                                                                  understanding tests
  -----------------------------------------------------------------------------------------------------------------------

Check the versions installed in the project before adopting examples
from documentation for a newer version.

------------------------------------------------------------------------

# 12. Final quality checklist

## 12.1 Functional completion

-   [ ] Customer can register.
-   [ ] Customer can log in.
-   [ ] Customer can view their identity.
-   [ ] Customer can browse and filter the menu.
-   [ ] Customer can place an order with multiple dishes.
-   [ ] Server calculates order price from the database.
-   [ ] Customer can list their own orders.
-   [ ] Customer can retrieve their own order.
-   [ ] Customer can cancel only a still-placed order.
-   [ ] Staff can start cooking.
-   [ ] Kitchen processes orders in the background.
-   [ ] Payment failure is handled per order.
-   [ ] Maximum two stoves are used concurrently.
-   [ ] Order statuses are streamed through SSE.
-   [ ] Staff can view the sales report.
-   [ ] Revenue counts delivered orders only.

## 12.2 Technical quality

-   [ ] All 67 tests pass.
-   [ ] `/docs` lists the required endpoints grouped by tag.
-   [ ] `/docs` includes the Authorize button.
-   [ ] Schemas validate request and response data.
-   [ ] Database sessions are managed correctly.
-   [ ] Passwords are hashed.
-   [ ] JWT expiration is enforced.
-   [ ] Staff-only routes are protected.
-   [ ] Order ownership is enforced.
-   [ ] State transitions are race-safe.
-   [ ] Background tasks do not block the request.
-   [ ] Payment failures do not cancel other orders.
-   [ ] Weather failures use the fallback estimate.
-   [ ] SSE terminates on terminal order states.
-   [ ] No secrets are committed.

## 12.3 Submission requirements

Submit:

1.  A GitHub repository link.
2.  A README explaining how to install and run the project.
3.  A short video or screenshots showing one complete order from
    registration to delivery.
4.  A repository check confirming `.env` is not tracked or committed.

Before submission, run:

``` bash
uv run pytest
```

Also verify that the app starts from a clean environment using the
README instructions.

------------------------------------------------------------------------

# 13. Assessment rubric

  ------------------------------------------------------------------------
  Assessment area       Full-credit condition                        Marks
  --------------------- --------------------- ----------------------------
  It works              All 67 tests pass and                           35
                        the app runs from     
                        registration through  
                        delivery.             

  API design            Correct methods and                             15
                        status codes, clear   
                        schemas and error     
                        messages.             

  Security              Hashed passwords,                               20
                        signed tokens, order  
                        privacy, staff-only   
                        access and no secrets 
                        in GitHub.            

  Async and kitchen     Background                                      15
                        processing, two       
                        stoves, time limits   
                        and retries.          

  Explain it            You can explain any                             15
                        selected              
                        file/function without 
                        relying on AI.        

  **Total**                                                        **100**

  Optional bonus        One extension from                         **+10**
                        the next section,     
                        with your own test.   
  ------------------------------------------------------------------------

A technically passing application is not enough by itself: be ready to
explain design decisions such as why another customer's order returns
`404`, why the kitchen claims orders atomically, and why payment failure
must be caught inside `process_order()`.

------------------------------------------------------------------------

# 14. Optional extensions --- only after the core project

The following ideas are listed as optional improvements in the project
presentation. Each extension must have its own tests.

## 14.1 Staff menu management

-   Add `POST /menu` to create dishes.
-   Add `PATCH /menu/{dish_id}` to update dishes.
-   Protect both endpoints with staff authorization.
-   Validate all incoming dish data.
-   Add tests for permissions, validation and persistence.

## 14.2 Dish photos

-   Add an image field or image metadata to dishes.
-   Accept uploads using FastAPI `UploadFile`.
-   Validate file type and size.
-   Store files safely.
-   Do not trust the uploaded filename.
-   Add tests for valid and invalid uploads.

## 14.3 Temporary login lockout

-   Track failed login attempts.
-   Lock an account for one minute after five wrong passwords.
-   Define how successful login and lockout expiry reset the counter.
-   Add tests for the threshold, lock duration and reset behavior.

## 14.4 WebSocket chat

-   Add a customer/kitchen chat using WebSockets.
-   Authenticate participants.
-   Ensure a customer can only access their own order conversation.
-   Add tests for connection authorization and message routing.

## 14.5 MCP menu tool

-   Expose the menu as an MCP tool using the approach referenced in the
    project brief (`app.mcp()`).
-   Define clear tool inputs and outputs.
-   Keep the tool's menu data consistent with the API.
-   Add a test for tool behavior.

## 14.6 Deployment and production improvements

The presentation also suggests:

-   Deploy the application. SQLite may reset in some deployment
    environments; consider Neon Postgres.
-   Run the application in Docker.
-   Build a separate Next.js frontend and configure CORS.
-   Add Alembic for database schema changes.
-   Add refresh tokens so users can remain logged in.

These are extensions, not prerequisites for the seven core milestones.

------------------------------------------------------------------------

# 15. Definition of done

The core project is complete only when all of the following are true:

1.  All seven milestones have been implemented.
2.  Every milestone's acceptance criteria are satisfied.
3.  All 67 provided tests pass.
4.  The API exposes the required endpoints with the correct tags and
    authorization behavior.
5.  The supplied frontend completes the full customer-to-delivery
    journey.
6.  The kitchen processes orders safely with no more than two
    simultaneous stove users.
7.  Payment failures remain isolated to their own orders.
8.  Live status updates work and terminate at terminal states.
9.  The staff sales report counts delivered orders correctly.
10. The README explains setup and execution.
11. `.env` and other secrets are not committed.
12. The developer can explain the implementation and the reasoning
    behind its important design decisions.

**Core principle:** Build the required behavior first, verify it with
the supplied tests, understand the implementation, and only then extend
the product.
