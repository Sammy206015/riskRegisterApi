
from django.db import transaction
from rest_framework import serializers

from .models import Risk, UserProfile


class RiskListSerializer(serializers.ModelSerializer):
    owner_name = serializers.SerializerMethodField()

    department_name = serializers.CharField(
        source="department.name",
        read_only=True,
        allow_null=True
    )

    category_name = serializers.CharField(
        source="category.name",
        read_only=True,
        allow_null=True
    )

    controls_count = serializers.IntegerField(
        read_only=True,
        default=0
    )
    
    controls = serializers.StringRelatedField(
        many=True,
        read_only=True)

    processes = serializers.StringRelatedField(many=True)

    class Meta:
        model = Risk
        fields = [
            "id",
            "title",
            "description",
            "status",
            "likelihood",
            "impact",
            "inherent_score",
            "residual_score",
            "owner_name",
            "department_name",
            "category_name",
            "controls_count",
            "controls",
            "processes",
            "created_at",
        ]

    def get_owner_name(self, obj):
        return obj.owner.get_full_name() or obj.owner.username


class RiskCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Risk
        fields = [
            "id",
            "title",
            "description",
            "category",
            "department",
            "status",
            "likelihood",
            "impact",
            "inherent_score",
            "residual_score",
            "owner",
            "controls",
            "processes",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "owner",
            "inherent_score",
            "created_at",
        ]

    def validate_likelihood(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Likelihood must be between 1 and 5."
            )
        return value

    def validate_impact(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Impact must be between 1 and 5."
            )
        return value

    def validate_department(self, department):
        request = self.context.get("request")

        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError(
                "Authentication is required."
            )

        try:
            user_tenant = request.user.profile.tenant
        except UserProfile.DoesNotExist:
            raise serializers.ValidationError(
                "User does not have an assigned tenant."
            )

        if department.tenant_id != user_tenant.id:
            raise serializers.ValidationError(
                "You cannot select a department belonging to another tenant."
            )

        return department

    @transaction.atomic
    def create(self, validated_data):
        controls = validated_data.pop("controls", [])
        processes = validated_data.pop("processes", [])

        request = self.context["request"]

        likelihood = validated_data.get("likelihood", 3)
        impact = validated_data.get("impact", 3)

        # Assign the logged-in user as the risk owner.
        validated_data["owner"] = request.user

        # Calculate inherent risk score on the server.
        validated_data["inherent_score"] = likelihood * impact

        risk = Risk.objects.create(**validated_data)

        risk.controls.set(controls)
        risk.processes.set(processes)

        return risk
