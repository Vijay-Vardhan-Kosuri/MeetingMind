from rest_framework import serializers

from apps.core.models import SystemConfiguration


class SystemConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemConfiguration
        fields = [
            "id",
            "key",
            "value",
            "value_type",
            "category",
            "description",
            "is_sensitive",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_by", "created_at", "updated_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.is_sensitive and data.get("value"):
            data["value"] = "********"
        return data
