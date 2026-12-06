
from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext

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


class RiskQueryPerformanceTests(APITestCase):

    def setUp(self):
        """Create records required for query performance testing."""

        self.tenant = Tenant.objects.create(
            name="Performance Test Tenant"
        )

        self.user = User.objects.create_user(
            username="performance_user",
            password="TestPassword123"
        )

        UserProfile.objects.create(
            user=self.user,
            tenant=self.tenant
        )

        self.department = Department.objects.create(
            tenant=self.tenant,
            name="Finance"
        )

        self.category = RiskCategory.objects.create(
            name="Operational Risk"
        )

        self.control = Control.objects.create(
            name="Internal Audit"
        )

        self.process = Process.objects.create(
            name="Financial Reporting"
        )

        self.client.force_authenticate(user=self.user)

        self.url = "/api/risks/"

    def create_risk(self, title):
        """Create a risk with related many-to-many records."""

        risk = Risk.objects.create(
            title=title,
            description="Performance test risk",
            category=self.category,
            department=self.department,
            owner=self.user,
            likelihood=3,
            impact=4,
            inherent_score=12,
        )

        risk.controls.add(self.control)
        risk.processes.add(self.process)

        return risk

    def get_query_count(self):
        """Measure SQL queries executed by the listing endpoint."""

        with CaptureQueriesContext(connection) as queries:
            response = self.client.get(self.url)

            self.assertEqual(response.status_code, 200)

        return len(queries)

    def test_query_count_does_not_grow_with_number_of_risks(self):
        """
        The number of SQL queries should remain approximately constant
        as more risk records are retrieved.

        This helps detect N+1 database query problems.
        """

        # Measure queries when retrieving one risk.
        self.create_risk("Risk 1")

        one_risk_query_count = self.get_query_count()

        # Add four more risks with related records.
        for number in range(2, 6):
            self.create_risk(f"Risk {number}")

        # Measure queries when retrieving five risks.
        five_risk_query_count = self.get_query_count()

        self.assertEqual(
            one_risk_query_count,
            five_risk_query_count,
            (
                "Database query count increased when retrieving "
                "additional risks. Check select_related() and "
                "prefetch_related() in the queryset."
            )
        )
