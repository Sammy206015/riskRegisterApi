# MITIGET BACKEND DEVELOPMENT EXERCISE

## Selected Challenge: Challenge 3 – Risk Register API

### 1. Introduction

This project implements a Risk Register API for an enterprise application using Python, Django REST Framework, and PostgreSQL.

The objective is to provide a backend service for managing organizational risks while maintaining data integrity, tenant-based data separation, input validation, and efficient database operations.

The implementation focuses on the core requirements of an enterprise risk management system.

### 2. Technology Selection and Justification

**Python and Django**

Django provides an established application structure, ORM, authentication support, and database management capabilities.

**Django REST Framework**

DRF was selected for API development because it provides serializers, generic API views, authentication, permissions, request validation, and response handling.

**PostgreSQL**

PostgreSQL provides relational database capabilities suitable for managing organizational records and their relationships.

**django-filter**

This library provides structured filtering capabilities for retrieving risk records based on selected criteria.

### 3. Database Design

The application contains the following models:

| Model | Responsibility |
|---|---|
| Tenant | Represents an organization |
| Department | Represents organizational departments |
| RiskCategory | Classifies risks |
| Control | Represents risk controls |
| Process | Represents business processes |
| Risk | Stores risk records and associated information |
| UserProfile | Associates users with their organizations |

#### Relationship design

- A tenant can have multiple departments.
- A department can have a parent department and multiple child departments.
- A user has one profile associated with a tenant.
- A risk belongs to a department, category, and owner.
- A risk can have multiple controls.
- A risk can have multiple processes.

Many-to-many relationships were selected for controls and processes because a risk may be addressed by multiple controls and may affect multiple business processes.

### 4. API Design

The main API endpoint is:

`/api/risks/`

The endpoint supports two HTTP methods.

**GET – Retrieve Risks**

Returns risks accessible to the authenticated user.

The listing serializer provides readable related information, including:

- Owner name
- Department name
- Category name
- Controls count
- Associated controls
- Associated processes

**POST – Create Risk**

Creates a new risk record.

The creation serializer validates the supplied information and handles the assignment of the authenticated user as the risk owner.

It also calculates the inherent risk score and saves associated controls and processes.

### 5. Risk Assessment Logic

The inherent risk score is calculated using:

`Inherent Risk Score = Likelihood × Impact`

Likelihood and impact are restricted to values between 1 and 5.

For example:

Likelihood = 4

Impact = 5

Inherent Risk Score = 20

The score is calculated on the server rather than being accepted as a trusted client-supplied value.

This helps maintain consistency and prevents clients from manipulating calculated risk values.

### 6. Tenant Isolation

The application associates users with tenants through the UserProfile model.

A risk is connected to a tenant through its department:

`User → UserProfile → Tenant`

`Risk → Department → Tenant`

During risk retrieval, the queryset is restricted using the authenticated user's tenant ID.

During risk creation, the serializer validates that the selected department belongs to the authenticated user's tenant.

A user without an assigned profile receives no risk records from the listing endpoint.

This approach establishes organizational data boundaries.

### 7. Department Hierarchy

The Department model uses a self-referencing foreign key to support parent-child relationships.

This allows the system to represent organizational structures.

The department filter:

1. Validates that the selected department belongs to the authenticated user's tenant.
2. Includes the selected department.
3. Retrieves its child departments.
4. Continues retrieving descendants at subsequent levels.
5. Returns risks associated with the selected department and its descendants.

This supports filtering across hierarchical departmental structures rather than only individual departments.

### 8. Filtering and Search

The application implements the following filters:

| Filter | Implementation |
|---|---|
| Status | Case-insensitive exact matching |
| Owner | Owner ID |
| Minimum score | Greater than or equal to |
| Maximum score | Less than or equal to |
| Department | Selected department and descendants |
| Search | Risk title |

Filters can be combined to narrow down the returned records.

### 9. Database Query Optimization

The risk listing queryset uses several Django ORM optimization techniques.

**select_related()**

Used for foreign-key relationships such as owner, department, and category.

This reduces additional queries when accessing related objects.

**prefetch_related()**

Used for many-to-many relationships such as controls and processes.

This retrieves related records efficiently when serializing multiple risks.

**Count() aggregation**

Used to calculate the number of associated controls within the database query.

**Ordering**

Risk records are ordered by creation date, with the newest records returned first.

These techniques help reduce unnecessary database queries and mitigate N+1 query problems.

### 10. Validation and Data Integrity

The creation serializer validates likelihood and impact values.

It also checks the department's tenant ownership.

The logged-in user is assigned as the risk owner, and the inherent score is calculated by the backend.

The creation process uses `transaction.atomic` to ensure that the risk creation and its many-to-many relationships are handled within a database transaction.

### 11. Testing Strategy

Automated tests are designed to validate the major application requirements.

The test coverage includes:

- Successful risk creation.
- Correct inherent risk score calculation.
- Invalid likelihood rejection.
- Invalid impact rejection.
- Automatic risk owner assignment.
- Protection against client-supplied owner and inherent score values.
- Rejection of another tenant's department.
- Tenant isolation during risk retrieval.
- Authentication requirements.
- Status filtering.
- Owner filtering.
- Minimum and maximum score filtering.
- Department descendant filtering.
- Search by risk title.
- Correct representation of associated controls and processes.
- Database query efficiency.

The tests use Django's testing framework and Django REST Framework's API test utilities.

### 12. Design Decisions and Trade-offs

**Separate creation and listing serializers**

Two serializers are used because creating a risk and presenting a risk have different requirements.

The creation serializer accepts relationship IDs and validates input, while the listing serializer presents readable related information.

**Tenant association through departments**

The Risk model does not duplicate the tenant field. Instead, tenant ownership is derived through the department relationship.

This avoids storing the same organizational relationship in multiple places.

**Backend-controlled risk calculations**

Calculated risk scores are generated by the backend to prevent reliance on potentially manipulated client input.

**Recursive department filtering**

The department filtering approach traverses the department hierarchy to include descendants without assuming that the organizational structure has only two levels.

### 13. Known Limitations and Future Improvements

Potential areas for improvement include:

- Implementing more granular role-based permissions.
- Introducing audit trails for risk creation and updates.
- Adding tenant-aware ownership to shared reference data where required.
- Implementing more advanced risk scoring methodologies.
- Adding reporting and analytics endpoints.
- Introducing background processing for resource-intensive operations.
- Expanding API documentation and integration tests.

### 14. Conclusion

The solution demonstrates the implementation of an enterprise-oriented Risk Register API using Django REST Framework and PostgreSQL.

The application addresses risk creation and retrieval, tenant isolation, departmental hierarchy, validation, filtering, and database query optimization.

The design separates application responsibilities across models, serializers, views, and filters to support maintainability and future development.

The implementation and testing strategy focus on correctness, security, and the ability to explain the technical decisions behind the solution.