from rest_framework import serializers
from django.contrib.auth.models import User
from .models import PriceAlert
from .prices import MOCK_PRICES


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "password", "email"]
        extra_kwargs = {
            "password": {"write_only": True, "min_length": 8},
            "email": {"required": True, "allow_blank": False},
        }

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class PriceAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceAlert
        fields = [
            "id",
            "threshold_price",
            "origin",
            "destination",
            "created_at",
            "status",
        ]

    read_only_fields = ["status", "created_at"]

    def validate_origin(self, value):
        return value.upper()

    def validate_destination(self, value):
        return value.upper()

    def validate_threshold_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Must be more than 0")
        return value

    def validate(self, data):
        route = f"{data['origin']}-{data['destination']}"
        if route not in MOCK_PRICES:
            raise serializers.ValidationError(f"No price feed for {route}")
        return data
