from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        # Allow authenticated users to view events [methods allowed : GET , HEAD , OPTIONS] 
        if request.method in SAFE_METHODS:
            return bool(
                request.user and request.user.is_authenticated
            )

        # Allow only admin/staff users to modify events
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )
