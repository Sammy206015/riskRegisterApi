
import django_filters

from .models import Risk, Department


class RiskFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(
        field_name="status",
        lookup_expr="iexact"
    )

    owner = django_filters.NumberFilter(
        field_name="owner_id"
    )

    min_score = django_filters.NumberFilter(
        field_name="inherent_score",
        lookup_expr="gte"
    )

    max_score = django_filters.NumberFilter(
        field_name="inherent_score",
        lookup_expr="lte"
    )

    department = django_filters.NumberFilter(
        method="filter_department"
    )

    class Meta:
        model = Risk
        fields = []

    def filter_department(self, queryset, name, value):
        tenant_id = self.request.user.profile.tenant_id

        # Only allow departments belonging to this tenant.
        selected = Department.objects.filter(
            id=value,
            tenant_id=tenant_id
        ).first()

        if selected is None:
            return queryset.none()

        department_ids = [selected.id]
        current_level = [selected.id]
        
        
        while current_level:
            children = list(
                Department.objects.filter(
                    parent_id__in=current_level,
                    tenant_id=tenant_id
                ).values_list("id", flat=True)
            )

            department_ids.extend(children)
            current_level = children

        return queryset.filter(
            department_id__in=department_ids
        )
