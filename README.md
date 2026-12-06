
# Mitiget Backend Development Assessment
## Challenge 3: Risk Register API with Scoped Access and Performance

**Developer:** Odeleye Samuel  
**Project:** Risk Register API  
**Framework:** Django  
**API Framework:** Django REST Framework  
**Database:** PostgreSQL  
**Language:** Python

---

## 1. Project Overview

This project implements a Risk Register API using Django and Django REST Framework.

The purpose of the application is to provide an API for creating and retrieving organizational risks while maintaining appropriate tenant-level access restrictions and efficient database queries.

The implementation supports:

- Creating and retrieving risks.
- Categorizing risks.
- Associating risks with controls and business processes.
- Filtering risks using multiple criteria.
- Retrieving risks across department hierarchies.
- Enforcing tenant isolation during risk creation.
- Automatically calculating inherent risk scores.
- Optimizing database queries to prevent the N+1 query problem.

The API uses PostgreSQL as its database and Django REST Framework for request handling, serialization, validation and response generation.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Web application framework |
| Django REST Framework | REST API development |
| PostgreSQL | Relational database |
| django-filter | API filtering |
| Django ORM | Database queries and relationships |

## 3. Database Models and Relationships

The application contains the following major models:

### 3.1 Tenant

The Tenant model represents an organization using the application.

Each tenant can have multiple departments and user profiles.

Important fields:

- `name`
- `created_at`

### 3.2 Department

The Department model represents organizational departments.

Each department belongs to a tenant.

It also contains a self-referencing foreign key called `parent`, which supports hierarchical department structures.

This allows departments to have parent departments and child departments.

Important fields:

- `tenant`
- `name`
- `parent`

The self-referencing relationship makes it possible to retrieve risks belonging to a selected department and its descendants.

### 3.3 RiskCategory

The RiskCategory model represents the different categories used to classify risks.

Important fields:

- `name`
- `description`

A risk can belong to a risk category.

### 3.4 Control

The Control model represents security or operational controls associated with risks.

Important fields:

- `name`
- `description`

A risk can have multiple controls, and a control can be associated with multiple risks.

This relationship is implemented using Django's `ManyToManyField`.

### 3.5 Process

The Process model represents organizational processes associated with risks.

Important fields:

- `name`
- `description`

The relationship between Risk and Process is also implemented using a many-to-many relationship.

### 3.6 Risk

The Risk model is the central model of the application.

It stores information about identified organizational risks.

Important fields include:

- `title`
- `description`
- `category`
- `owner`
- `department`
- `status`
- `likelihood`
- `impact`
- `inherent_score`
- `residual_score`
- `controls`
- `processes`
- `created_at`

The model establishes relationships with the owner, department, category, controls and processes.

The inherent score is calculated using:

**Inherent Risk Score = Likelihood × Impact**

Both likelihood and impact are restricted to values between 1 and 5.

### 3.7 UserProfile

The UserProfile model connects an authenticated user to a tenant.

It contains:

- `user`
- `tenant`

This relationship allows the application to identify the organization associated with the authenticated user and enforce tenant-level restrictions.

---

## 4. API Endpoint

The implemented API endpoint is:

`/api/risks/`

It supports two primary HTTP methods.

### GET – Retrieve Risks

Retrieves risks belonging to the authenticated user's tenant.

Example:

`GET /api/risks/`

The response includes:

- Risk ID
- Title
- Description
- Status
- Likelihood
- Impact
- Inherent score
- Residual score
- Owner's name
- Department name
- Category name
- Number of linked controls
- Associated processes
- Creation date

The endpoint also supports pagination through Django REST Framework.

### POST – Create a Risk

Creates a new risk record.

Example request:

```json
{
    "title": "Unauthorized access to company systems",
    "description": "Employees may gain access to company systems without proper authorization.",
    "category": 1,
    "department": 1,
    "status": "open",
    "likelihood": 4,
    "impact": 5,
    "controls": [1],
    "processes": [1]
}
```

The owner is automatically assigned from the authenticated user.

The inherent score is calculated on the server rather than being controlled by the client.

---

## 5. Filtering and Search Implementation

The API supports the required filtering options using django-filter and Django REST Framework's SearchFilter.

### 5.1 Status Filter

Filters risks according to their current status.

Example:

`GET /api/risks/?status=open`

### 5.2 Department Filter

Filters risks belonging to a selected department.

The implementation also retrieves risks associated with child departments and their descendants.

Example:

`GET /api/risks/?department=1`

The implementation uses the department's parent-child relationship to identify the relevant department IDs before filtering the risks.

### 5.3 Owner Filter

Filters risks using the owner's user ID.

Example:

`GET /api/risks/?owner=1`

### 5.4 Risk Score Range Filter

The API supports minimum and maximum inherent risk score filtering.

Minimum score:

`GET /api/risks/?min_score=15`

Maximum score:

`GET /api/risks/?max_score=12`

Combined score range:

`GET /api/risks/?min_score=10&max_score=12`

The filters use Django ORM's greater-than-or-equal-to (`gte`) and less-than-or-equal-to (`lte`) lookup expressions.

### 5.5 Title Search

The API supports searching risks by title.

Example:

`GET /api/risks/?search=Unauthorized`

The search functionality is implemented using Django REST Framework's SearchFilter.

---

## 6. Tenant Isolation and Access Control

Tenant isolation is implemented to prevent users from creating risks under departments belonging to another organization.

The authenticated user's tenant is obtained through the UserProfile relationship.

During risk creation, the serializer validates the selected department against the user's tenant.

If the department belongs to another tenant, the API rejects the request with HTTP 400 Bad Request and returns a clear validation error.

Example error:

```json
{
    "department": [
        "You cannot select a department belonging to another tenant."
    ]
}
```

The GET endpoint also restricts the returned risks to the authenticated user's tenant.

This prevents users from retrieving risks belonging to other tenants through the implemented endpoint.

---

## 7. Server-Side Inherent Risk Score Calculation

The inherent risk score is calculated on the backend using the following formula:

**Inherent Score = Likelihood × Impact**

The `inherent_score` field is configured as read-only in the creation serializer.

During the creation process, the backend retrieves the likelihood and impact values and calculates the score before saving the risk.

This prevents clients from submitting arbitrary inherent risk scores.

For example:

- Likelihood: 2
- Impact: 3
- Submitted inherent score: 999

The API saves the calculated score as 6 rather than accepting the submitted value of 999.

This ensures consistency and integrity in risk score calculation.

---

## 8. Input Validation and Error Handling

The application validates likelihood and impact values.

Both fields must contain values between 1 and 5.

Invalid values are rejected by Django REST Framework with HTTP 400 Bad Request.

The model's field choices and serializer validation help prevent invalid risk assessments from being stored.

The application also provides validation for department ownership and missing tenant profiles.

---

## 9. Database Query Optimization

One of the important considerations in this implementation is preventing the N+1 query problem.

The API retrieves related objects such as owners, departments, categories, controls and processes.

Without query optimization, retrieving multiple risks could result in additional database queries for each related object.

To address this, the implementation uses the following Django ORM methods:

### 9.1 select_related()

The `select_related()` method is used for foreign-key relationships:

- Owner
- Department
- Category

This retrieves related objects through SQL joins rather than issuing separate queries for each risk.

### 9.2 prefetch_related()

The `prefetch_related()` method is used for many-to-many relationships:

- Controls
- Processes

This retrieves related controls and processes in bulk rather than querying them separately for every risk.

### 9.3 annotate() and Count()

The `annotate()` method combined with `Count()` is used to calculate the number of controls associated with each risk.

The implementation uses `distinct=True` to avoid duplicate control counts caused by joins.

### 9.4 Query Performance Verification

Database query performance was examined using Django's `CaptureQueriesContext`.

The API was tested with seven risk records.

The observed result was:

| Metric | Result |
|---|---:|
| HTTP status | 200 |
| Risks retrieved | 7 |
| Total database queries | 5 |

The five queries consisted of:

1. Retrieving the authenticated user's tenant profile.
2. Counting the matching risks for pagination.
3. Retrieving the risks and their foreign-key relationships, including the annotated controls count.
4. Prefetching all linked controls.
5. Prefetching all linked processes.

This demonstrates that related controls and processes are retrieved in bulk rather than through individual queries for each risk.

The use of `select_related()`, `prefetch_related()` and `annotate()` reduces unnecessary database access and addresses the N+1 query problem.

---

## 10. Implementation Testing and Verification

The following functional checks were performed during development.

| Test | Expected result | Observed result |
|---|---|---|
| Retrieve risks | HTTP 200 | Passed |
| Create a risk | HTTP 201 | Passed |
| Calculate inherent score | Server calculates likelihood × impact | Passed |
| Submit a fake inherent score | Server ignores submitted score | Passed |
| Assign controls and processes | Relationships are saved | Passed |
| Filter by status | Only matching statuses returned | Passed |
| Search by title | Matching risks returned | Passed |
| Filter by owner | Matching owner's risks returned | Passed |
| Filter by minimum score | Matching score range returned | Passed |
| Filter by maximum score | Matching score range returned | Passed |
| Filter by combined score range | Risks within the specified range returned | Passed |
| Filter by department | Matching department risks returned | Passed |
| Include child departments | Descendant department risks returned | Passed |
| Assign another tenant's department | Request rejected | Passed |
| Invalid likelihood | HTTP 400 | Passed |
| Invalid impact | HTTP 400 | Passed |
| Query performance | Five queries for seven risks | Verified |

These checks were performed using the Django browsable API, browser requests and Django's APIClient through the Django shell.

---

## 11. Technical Decisions and Justifications

The following implementation decisions were made:

**1. Django REST Framework**

DRF was selected to simplify API development, serialization, request validation and response handling.

**2. PostgreSQL**

PostgreSQL was used as the relational database because the application requires structured data and multiple relationships between entities.

**3. Many-to-many relationships**

Controls and processes were implemented as many-to-many relationships because a risk may have multiple controls and processes, while each control or process may be associated with multiple risks.

**4. Self-referencing department relationship**

The Department model uses a self-referencing foreign key to support hierarchical organizational structures.

**5. UserProfile tenant relationship**

The UserProfile model provides a direct association between an authenticated user and their organization, allowing tenant-level validation and filtering.

**6. Server-side score calculation**

The inherent risk score is calculated by the backend to prevent clients from manipulating the calculated value.

**7. Query optimization**

Django ORM optimization methods were used to reduce unnecessary database queries and prevent the N+1 query problem.


**PROJECT STRUCTURE**
mitiget-risk-register/
│
├── config/
│   ├── settings.py
│   ├── urls.py
|   ├── asgi.py
│   └── wsgi.py
│
├── risks/
│   ├── migrations/
|   ├── admin.py
|   ├── app.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── filters.py
│   ├── urls.py
│   └── tests.py
│
├── manage.py
├── .env
└── README.md


---

## 12. Conclusion

The Risk Register API implements the required functionality for Challenge 3.

It supports risk creation and retrieval, department hierarchy filtering, owner and status filtering, score range filtering, title search, control and process associations, tenant isolation and server-side risk score calculation.

Database query optimization was also implemented and verified using Django's query capture utilities.

The implementation demonstrates the use of Django REST Framework, relational database modelling, serializer validation, multi-tenant access restrictions and efficient ORM query techniques.

---

**Selected Assessment:** Challenge 3 – Risk Register API with Scoped Access and Performance.

**Project Status:** Core implementation completed and manually tested.