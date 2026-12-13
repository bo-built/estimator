from rest_framework import serializers
from django.conf import settings

from usermanager import services


class UserProfileSerializer(serializers.Serializer):
    pk = serializers.IntegerField(read_only=True, required=False)
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(max_length=255, required=False)
    username = serializers.CharField(max_length=150, required=False)
    is_demo = serializers.BooleanField(
        source="appuser.is_demo",
        read_only=True
    )

    hours_until_expiration = serializers.IntegerField(
        source="appuser.hours_until_expiration",
        read_only=True
    )

    def validate_email(self, value):
        if not services.email_is_unique(value, exclude_user=self.context.get("user")):
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_username(self, value):
        if not services.username_is_unique(value, exclude_user=self.context.get("user")):
            raise serializers.ValidationError("A user with this username already exists.")
        return value


class NewPasswordSerializer(serializers.Serializer):
    new_password = serializers.CharField(
        min_length=settings.APP_USER_SETTINGS['password_min_length'],
        write_only=True
    )
    confirm_new_password = serializers.CharField(
        min_length=settings.APP_USER_SETTINGS['password_min_length'],
        write_only=True
    )
    current_password = serializers.CharField(
        min_length=settings.APP_USER_SETTINGS['password_min_length'],
        write_only=True
    )

    def validate(self, attrs):
        if attrs.get("new_password") != attrs.get("confirm_new_password"):
            raise serializers.ValidationError({
                "confirm_new_password": "Password fields didn't match."
            })

        if not self.context['user'].check_password(attrs.get("current_password")):
            raise serializers.ValidationError({
                "current_password": "Current password is incorrect."
            })

        if self.context['user'].check_password(attrs.get("new_password")):
            raise serializers.ValidationError({
                "new_password": "The new password must be different from the current password."
            })
        return attrs

    def validate_new_password(self, value):
        errors = services.validate_password_strength(value)
        if errors:
            raise serializers.ValidationError(
                "Password must contain: {}".format(
                    ', '.join(errors)
                )
            )
        return value


class UserRegistrationSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=255)
    username = serializers.CharField(max_length=150, required=False)
    password = serializers.CharField(
        min_length=settings.APP_USER_SETTINGS['password_min_length'],
        write_only=True
    )
    confirm_password = serializers.CharField(
        min_length=settings.APP_USER_SETTINGS['password_min_length'],
        write_only=True
    )

    def validate(self, attrs):
        if not settings.APP_USER_SETTINGS['use_username'] and not attrs.get("username"):
            raise serializers.ValidationError({"username": "This field is required."})
        if attrs.get("password") != attrs.get("confirm_password"):
            raise serializers.ValidationError({
                "confirm_password": "Password fields didn't match."
            })
        return attrs

    def validate_email(self, value):
        if not services.email_is_unique(value):
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_username(self, value):
        if not services.username_is_unique(value):
            raise serializers.ValidationError("A user with this username already exists.")
        return value

    def validate_password(self, value):
        errors = services.validate_password_strength(value)
        if errors:
            raise serializers.ValidationError(
                "Password must contain: {}".format(
                    ', '.join(errors)
                )
            )
        return value


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=255)
    password = serializers.CharField(min_length=8, write_only=True)
