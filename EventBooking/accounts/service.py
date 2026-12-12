from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

User = get_user_model()


@transaction.atomic
def register_user(validated_data):

    validated_data.pop('confirm_password')

    user = User.objects.create_user(
        email=validated_data['email'],
        full_name=validated_data['full_name'],
        password=validated_data['password']
    )

    return user



def login_user(email, password):

    user = authenticate(email=email, password=password)

    if user is None:
        return None

    refresh = RefreshToken.for_user(user)

    return {
        'user': user,
        'refresh': str(refresh),
        'access': str(refresh.access_token)
    }

def logout_user(refresh_token):

    token = RefreshToken(refresh_token)
    token.blacklist()

    return True