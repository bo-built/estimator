from django.conf import settings
from django.contrib.auth import login
from django.db import IntegrityError
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from usermanager import serializers, services


class RegisterUser(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = serializers.UserRegistrationSerializer(data=request.data)

        if serializer.is_valid():
            data = serializer.validated_data
            data.pop('confirm_password', None)
            try:
                if settings.APP_USER_SETTINGS['use_username']:
                    services.create_user_with_username(**data)
                else:
                    data.pop('username', None)  # in case username is there
                    services.create_user_with_email(**data)

            except IntegrityError:
                # safeguard race condition - it is technically possible that inbetween
                # validation and database save, a username gets taken
                return Response(
                    {
                        'status': 'error',
                        'message': 'An account with that email or username already exists.',
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                {
                    'status': 'success',
                    'message': 'user registration complete',
                },
                status=status.HTTP_201_CREATED,
            )

        else:
            return Response(
                {
                    'status': 'data error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class GetUser(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        if request.user.is_authenticated:
            serializer = serializers.UserProfileSerializer(request.user)
            return Response(serializer.data)
        else:
            return Response({})


class UpdateUser(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        serializer = serializers.UserProfileSerializer(
            data=request.data,
            context={"user": request.user},
            partial=True,
        )

        if serializer.is_valid():
            try:
                services.update_user(request.user, **serializer.validated_data)
            except IntegrityError:
                # safeguard race condition - it is technically possible that inbetween
                # validation and database save, a username gets taken
                return Response(
                    {
                        'status': 'error',
                        'message': 'An account with that email or username already exists.',
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                {
                    'status': 'success',
                    'message': 'user profile updated',
                    'user': serializer.data,
                },
                status=status.HTTP_200_OK,
            )
        else:
            return Response(
                {
                    'status': 'data error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class UpdateUserPassword(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        serializer = serializers.NewPasswordSerializer(
            data=request.data,
            context={"user": request.user},
            partial=True,
        )

        if serializer.is_valid():
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            return Response(
                {
                    'status': 'success',
                    'message': 'Password updated successfully',
                },
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {
                    'status': 'data error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class DemoUser(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            demo_user = services.generate_demo_user()
            login(request, demo_user, backend="django.contrib.auth.backends.ModelBackend")
            serializer = serializers.UserProfileSerializer(demo_user)
            return Response(
                {
                    'status': 'ok',
                    'message': 'demo user generated and logged in',
                    'user': serializer.data,
                }
            )
        except Exception:
            return Response(
                {
                    'status': 'data error',
                    'message': 'error creating demo user',
                },
                status=status.HTTP_400_BAD_REQUEST
            )
