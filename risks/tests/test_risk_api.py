
from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from risks.models import (
    Tenant,
    Department,
    RiskCategory,
    Control,
    Process,
    Risk,
    UserProfile,
)


User = get_user_model()


class RiskAPITests(APITestCase):

    def setUp(self):
        """Create test organizations, users and related records."""

        self.tenant_a = Tenant.objects.create(name="Company A")
        self.tenant_b = Tenant.objects.create(name="Company B")

        self.user_a = User.objects.create_user(
            username="user_a",
            password="TestPassword123"
        )

        self.user_b = User.objects.create_user(
            username="user_b",
            password="TestPassword123"
        )

        UserProfile.objects.create(
            user=self.user_a,
            tenant=self.tenant_a
        )

        UserProfile.objects.create(
            user=self.user_b,
            tenant=self.tenant_b
        )

        self.department_a = Department.objects.create(
            tenant=self.tenant_a,
            name="Finance"
        )

        self.child_department = Department.objects.create(
            tenant=self.tenant_a,
            name="Accounts",
            parent=self.department_a
        )

        self.grandchild_department = Department.objects.create(
            tenant=self.tenant_a,
            name="Payables",
            parent=self.child_department
        )

        self.other_department = Department.objects.create(
            tenant=self.tenant_a,
            name="Human Resources"
        )

        self.department_b = Department.objects.create(
            tenant=self.tenant_b,
            name="Operations"
        )

        self.category = RiskCategory.objects.create(
            name="Operational Risk",
            description="Operational risks"
        )

        self.control_1 = Control.objects.create(
            name="Internal Audit"
        )

        self.control_2 = Control.objects.create(
            name="Approval Process"
        )

        self.process_1 = Process.objects.create(
            name="Financial Reporting"
        )

        self.process_2 = Process.objects.create(
            name="Account Reconciliation"
        )

        self.url = reverse("risk-list-create")

        self.client.force_authenticate(user=self.user_a)

    def create_risk(
        self,
        title="Test Risk",
        department=None,
        owner=None,
        likelihood=3,
        impact=3,
        status_value="open",
    ):
        """Create a risk directly for retrieval and filtering tests."""

        return Risk.objects.create(
            title=title,
            description="Test risk description",
            category=self.category,
            department=department or self.department_a,
            owner=owner or self.user_a,
            likelihood=likelihood,
            impact=impact,
            inherent_score=likelihood * impact,
            status=status_value,
        )

    @staticmethod
    def get_results(response):
        """Support paginated and non-paginated list responses."""

        if isinstance(response.data, dict):
            return response.data.get("results", [])

        return response.data

    # RISK CREATION

    def test_successful_risk_creation(self):
        """An authenticated user can create a risk."""

        data = {
            "title": "Financial Fraud",
            "description": "Potential financial fraud",
            "category": self.category.id,
            "department": self.department_a.id,
            "likelihood": 4,
            "impact": 5,
            "controls": [
                self.control_1.id,
                self.control_2.id,
            ],
            "processes": [
                self.process_1.id,
                self.process_2.id,
            ],
        }

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        risk = Risk.objects.get(title="Financial Fraud")

        self.assertEqual(risk.owner, self.user_a)
        self.assertEqual(risk.inherent_score, 20)
        self.assertEqual(risk.controls.count(), 2)
        self.assertEqual(risk.processes.count(), 2)

    def test_inherent_score_calculation(self):
        """The score must equal likelihood multiplied by impact."""

        data = {
            "title": "System Failure",
            "category": self.category.id,
            "department": self.department_a.id,
            "likelihood": 4,
            "impact": 3,
        }

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        risk = Risk.objects.get(title="System Failure")

        self.assertEqual(risk.inherent_score, 12)

    def test_owner_is_assigned_from_authenticated_user(self):
        """The client cannot choose another risk owner."""

        data = {
            "title": "Owner Assignment Test",
            "category": self.category.id,
            "department": self.department_a.id,
            "likelihood": 2,
            "impact": 3,
            "owner": self.user_b.id,
        }

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        risk = Risk.objects.get(
            title="Owner Assignment Test"
        )

        self.assertEqual(risk.owner, self.user_a)

    def test_client_cannot_override_inherent_score(self):
        """The backend must calculate the inherent score."""

        data = {
            "title": "Score Override Test",
            "category": self.category.id,
            "department": self.department_a.id,
            "likelihood": 2,
            "impact": 3,
            "inherent_score": 999,
        }

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        risk = Risk.objects.get(
            title="Score Override Test"
        )

        self.assertEqual(risk.inherent_score, 6)

    # VALIDATION

    def test_invalid_likelihood_is_rejected(self):
        """Likelihood values outside 1-5 must be rejected."""

        for value in [0, 6]:
            with self.subTest(likelihood=value):

                data = {
                    "title": "Invalid Likelihood",
                    "category": self.category.id,
                    "department": self.department_a.id,
                    "likelihood": value,
                    "impact": 3,
                }

                response = self.client.post(
                    self.url,
                    data,
                    format="json"
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

    def test_invalid_impact_is_rejected(self):
        """Impact values outside 1-5 must be rejected."""

        for value in [0, 6]:
            with self.subTest(impact=value):

                data = {
                    "title": "Invalid Impact",
                    "category": self.category.id,
                    "department": self.department_a.id,
                    "likelihood": 3,
                    "impact": value,
                }

                response = self.client.post(
                    self.url,
                    data,
                    format="json"
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

    def test_another_tenant_department_is_rejected(self):
        """A user cannot create a risk in another tenant's department."""

        data = {
            "title": "Cross Tenant Risk",
            "category": self.category.id,
            "department": self.department_b.id,
            "likelihood": 3,
            "impact": 4,
        }

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # TENANT ISOLATION

    def test_user_only_sees_own_tenant_risks(self):
        """The listing endpoint must isolate tenant records."""

        self.create_risk(
            title="Company A Risk",
            department=self.department_a
        )

        self.create_risk(
            title="Company B Risk",
            department=self.department_b,
            owner=self.user_b
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("Company A Risk", titles)
        self.assertNotIn("Company B Risk", titles)

    def test_user_without_profile_gets_empty_list(self):
        """A user without a profile should receive no risk records."""

        user = User.objects.create_user(
            username="no_profile",
            password="TestPassword123"
        )

        self.client.force_authenticate(user=user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_results(response), [])

    # FILTERING

    def test_filter_by_status(self):
        """The status filter returns matching records."""

        self.create_risk(
            title="Open Risk",
            status_value="open"
        )

        self.create_risk(
            title="Resolved Risk",
            status_value="resolved"
        )

        response = self.client.get(
            self.url,
            {"status": "OPEN"}
        )

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("Open Risk", titles)
        self.assertNotIn("Resolved Risk", titles)

    def test_filter_by_owner(self):
        """The owner filter returns risks belonging to the owner."""

        self.create_risk(
            title="Owned Risk",
            owner=self.user_a
        )

        response = self.client.get(
            self.url,
            {"owner": self.user_a.id}
        )

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("Owned Risk", titles)

    def test_filter_by_minimum_score(self):
        """The minimum score filter uses greater-than-or-equal."""

        self.create_risk(
            title="Low Score",
            likelihood=1,
            impact=2
        )

        self.create_risk(
            title="High Score",
            likelihood=4,
            impact=5
        )

        response = self.client.get(
            self.url,
            {"min_score": 10}
        )

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("High Score", titles)
        self.assertNotIn("Low Score", titles)

    def test_filter_by_maximum_score(self):
        """The maximum score filter uses less-than-or-equal."""

        self.create_risk(
            title="Low Score",
            likelihood=1,
            impact=2
        )

        self.create_risk(
            title="High Score",
            likelihood=4,
            impact=5
        )

        response = self.client.get(
            self.url,
            {"max_score": 5}
        )

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("Low Score", titles)
        self.assertNotIn("High Score", titles)

    def test_department_filter_includes_descendants(self):
        """Department filtering includes all descendant departments."""

        self.create_risk(
            title="Finance Risk",
            department=self.department_a
        )

        self.create_risk(
            title="Accounts Risk",
            department=self.child_department
        )

        self.create_risk(
            title="Payables Risk",
            department=self.grandchild_department
        )

        self.create_risk(
            title="HR Risk",
            department=self.other_department
        )

        response = self.client.get(
            self.url,
            {"department": self.department_a.id}
        )

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("Finance Risk", titles)
        self.assertIn("Accounts Risk", titles)
        self.assertIn("Payables Risk", titles)
        self.assertNotIn("HR Risk", titles)

    def test_department_filter_rejects_other_tenant(self):
        """A department outside the user's tenant returns no results."""

        self.create_risk(title="Company A Risk")

        response = self.client.get(
            self.url,
            {"department": self.department_b.id}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_results(response), [])

    # SEARCH

    def test_search_by_title(self):
        """The search backend searches risk titles."""

        self.create_risk(title="Database Failure")
        self.create_risk(title="Employee Misconduct")

        response = self.client.get(
            self.url,
            {"search": "Database"}
        )

        titles = [
            item["title"]
            for item in self.get_results(response)
        ]

        self.assertIn("Database Failure", titles)
        self.assertNotIn("Employee Misconduct", titles)

    # RESPONSE RELATIONSHIPS

    def test_list_returns_controls_and_processes(self):
        """The listing response includes associated controls and processes."""

        risk = self.create_risk(title="Relationship Test")

        risk.controls.set([
            self.control_1,
            self.control_2
        ])

        risk.processes.set([
            self.process_1,
            self.process_2
        ])

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        results = self.get_results(response)

        item = next(
            risk_data
            for risk_data in results
            if risk_data["title"] == "Relationship Test"
        )

        self.assertEqual(item["controls_count"], 2)

        self.assertEqual(
            set(item["controls"]),
            {"Internal Audit", "Approval Process"}
        )

        self.assertEqual(
            set(item["processes"]),
            {
                "Financial Reporting",
                "Account Reconciliation"
            }
        )

    # AUTHENTICATION

    def test_unauthenticated_user_cannot_access_risks(self):
        """Unauthenticated users cannot access protected endpoints."""

        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertIn(
            response.status_code,
            [401, 403]
        )
