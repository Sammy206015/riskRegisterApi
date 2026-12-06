# Mitiget Risk Register API

## Project Overview

The Mitiget Risk Register API is a backend enterprise application developed using Python, Django REST Framework, and PostgreSQL.

The application provides an API for creating and retrieving organizational risk records. It supports risk categorization, departmental organization, risk ownership, associated controls and business processes, risk scoring, filtering, and tenant-based data isolation.

The solution focuses on data integrity, access control, maintainability, and efficient database operations.

## Technology Stack

- **Programming Language:** Python
- **Backend Framework:** Django
- **API Framework:** Django REST Framework
- **Database:** PostgreSQL
- **Filtering:** django-filter
- **ORM:** Django ORM
- **Testing:** Django Test Framework and DRF API Test Client

## Core Features

### 1. Tenant Management

The application supports multiple organizations through the Tenant model.

Each department belongs to an organization, and users are associated with an organization through their UserProfile.

### 2. Department Hierarchy

Departments support parent-child relationships through a self-referencing foreign key.

This allows organizational structures such as:

- Finance
  - Accounts
  - Internal Audit
- Operations
  - Logistics

Department-based filtering includes the selected department and its descendants.

### 3. Risk Management

Users can create and retrieve risk records containing:

- Title
- Description
- Risk category
- Department
- Risk status
- Likelihood
- Impact
- Inherent risk score
- Residual risk score
- Risk owner
- Associated controls
- Associated processes

### 4. Risk Score Calculation

The inherent risk score is calculated automatically by the backend.

**Formula:**

`Inherent Risk Score = Likelihood × Impact`

Both likelihood and impact are restricted to values between 1 and 5.

### 5. Controls and Processes

A risk can be associated with multiple controls and business processes.

The application uses many-to-many relationships to represent these associations.

### 6. Authentication and Tenant Isolation

The risk API requires authentication.

Users retrieve risk records belonging to their assigned organization. Tenant access is determined through the user's profile and the department associated with each risk.

### 7. Filtering and Search

The risk listing endpoint supports:

| Parameter | Description |
|---|---|
| `status` | Filters by risk status |
| `owner` | Filters by owner ID |
| `min_score` | Returns risks with an inherent score greater than or equal to the specified value |
| `max_score` | Returns risks with an inherent score less than or equal to the specified value |
| `department` | Filters by department, including its descendants |
| `search` | Searches risk titles |

Example:

`/api/risks/?status=open`

`/api/risks/?min_score=10`

`/api/risks/?max_score=15`

`/api/risks/?owner=1`

`/api/risks/?department=2`

`/api/risks/?search=financial`

Filters can also be combined.

Example:

`/api/risks/?status=open&min_score=10&department=2`

## API Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/api/risks/` | Retrieve accessible risk records |
| POST | `/api/risks/` | Create a new risk record |

The `/api/` prefix assumes the project-level URL configuration includes the risks URLs under that prefix.

## Sample Risk Creation Request

**POST** `/api/risks/`

Content-Type: `application/json`

```json
{
    "title": "Financial Data Breach",
    "description": "Unauthorized access to financial records.",
    "category": 1,
    "department": 1,
    "status": "open",
    "likelihood": 4,
    "impact": 5,
    "controls": [1, 2],
    "processes": [1, 2]
}
```

The backend automatically:

- Assigns the authenticated user as the risk owner.
- Calculates the inherent risk score.
- Validates likelihood and impact.
- Checks that the selected department belongs to the user's organization.
- Saves the associated controls and processes.

## Sample Response

A successful creation request returns HTTP `201 Created`.

The response follows the fields defined by the risk creation serializer.

A risk listing response includes additional readable information, such as owner name, department name, category name, controls count, and associated controls and processes.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sammy206015/riskRegisterApi.git
```

Navigate into the project:

```bash
cd mitiget-risk-register
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate it on Linux or macOS:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Ensure PostgreSQL is installed and running.

Create a PostgreSQL database for the project and configure the database credentials in your Django settings.

The database configuration should include:

- Database name
- Database user
- Database password
- Database host
- Database port

Do not commit database passwords or other secrets to the GitHub repository.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

The development server will normally be available at:

`http://127.0.0.1:8001/`

## Authentication

The risk endpoints are protected using Django REST Framework's `IsAuthenticated` permission class.

A user must authenticate before accessing the protected endpoints.

The authentication mechanism must be configured in the Django REST Framework settings.

## Running Automated Tests

Run all project tests:

```bash
python manage.py test
```

Run tests for the risks application:

```bash
python manage.py test risks
```

Run tests with detailed output:

```bash
python manage.py test risks -v 2
```

The automated tests cover risk creation, validation, risk score calculation, tenant isolation, authentication, filtering, department hierarchy, and database query behaviour.

## Database Query Optimization

The risk listing queryset uses:

- `select_related()` to retrieve foreign-key relationships efficiently.
- `prefetch_related()` to retrieve many-to-many relationships.
- `Count()` aggregation to calculate the number of associated controls.
- `order_by()` to return the newest risk records first.

These techniques help reduce unnecessary database queries when retrieving related information.

## Project Structure

```text
mitiget-risk-register/
│
├── manage.py
├── requirements.txt
├── README.md
├── CHALLENGE_DOCUMENTATION.md
│
└── risks/
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── filters.py
    ├── urls.py
    ├── migrations/
    └── tests/
```

## Implementation Considerations

The solution separates database models, serializers, views, and filters to maintain a clear application structure.

Business rules such as risk score calculation and department validation are handled on the backend rather than relying on client-side input.

Tenant isolation is implemented through the relationship between users, tenants, departments, and risks.

Many-to-many relationships are used for controls and processes because each risk may have several associated controls and business processes.

## Future Improvements

Possible future improvements include:

- Expanded role-based access control.
- Risk audit trails and activity logs.
- More advanced risk scoring methodologies.
- Additional reporting and analytics endpoints.
- Background processing for large-scale operations.
- More comprehensive API documentation.

## Author

Developed as part of the Mitiget Backend Development Exercise.

**Selected Challenge:** Risk Register API

**Backend:** Python, Django REST Framework, PostgreSQL