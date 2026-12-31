from django.contrib.auth import authenticate
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import AccessToken
from django.shortcuts import get_object_or_404  # NEW
from django.http import Http404
from rest_framework import generics, status
from .serializers import LoginSerializer, RegisterSerializer, PriceAlertSerializer
from .models import PriceAlert


def auth_response(user):
    return {
        "username": user.username,
        "access": str(AccessToken.for_user(user)),
        "role": user.profile.role,
    }


class RegisterView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(auth_response(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)

        if user is None:
            return Response(
                {"error": "Invalid username or password"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(auth_response(user), status=status.HTTP_200_OK)


class AlertListCreateView(generics.ListCreateAPIView):
    serializer_class = PriceAlertSerializer

    def get_queryset(self):
        return PriceAlert.objects.filter(user=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        return serializer.save(user=self.request.user)


class AlertDeactivateView(APIView):
    def delete(self, request, id):
        alert = get_object_or_404(PriceAlert, id=id)
        if alert.user != request.user:
            raise Http404("No PriceAlert matches the given query.")
        alert.status = PriceAlert.Status.INACTIVE
        alert.save()
        return Response({"status": alert.status})
