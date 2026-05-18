from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        owner = getattr(obj, "user", None)

        if owner is None:
            owner = getattr(obj, "from_user", None)

        if owner is None:
            owner = getattr(obj, "viewer", None)

        return owner == request.user or request.user.is_staff


class IsCurrentUserOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj == request.user or request.user.is_staff
