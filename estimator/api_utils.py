from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated


class AuthenticatedApiView(APIView):
    def get_permissions(self):
        return [IsAuthenticated()]
