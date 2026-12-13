from rest_framework.views import APIView, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from common.response import api_response
from .serializer import LoginSerializer, LogoutSerializer, RegisterSerializer,UserSerializer
from .service import login_user, logout_user

class RegisterView(APIView):

    permission_classes = [AllowAny]
    throttle_scope = 'register'

    def post(self, request):

        serializer = RegisterSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return api_response(
            message="User registered successfully.",
            data={
                "user": UserSerializer(user).data
            },
            status_code=status.HTTP_201_CREATED
        )

# Create your views here.
class LoginView(APIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer
    throttle_scope = 'login'

    def post(self, request):

        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = login_user(serializer.validated_data['email'], serializer.validated_data['password'])

        if token is None:
            return api_response(
                message="Invalid credentials.",
                data=None,
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            
        return api_response(
            message="Login successful.",
            data={
                "user": UserSerializer(token["user"]).data,
                "refresh": token["refresh"],
                "access": token["access"]
            },
            status_code=status.HTTP_200_OK
        )


class LogoutView(APIView):

    permission_classes = [IsAuthenticated]
    throttle_scope = 'login'

    def post(self, request):

        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            logout_user(
                serializer.validated_data['refresh']
            )

            return api_response(
                message="Logout successful.",
                data=None,
                status_code=status.HTTP_200_OK
            )

        except Exception:
            return api_response(
                message="Invalid or expired refresh token.",
                data=None,
                status_code=status.HTTP_400_BAD_REQUEST
            )