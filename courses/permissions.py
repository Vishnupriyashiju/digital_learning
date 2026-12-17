
from rest_framework.permissions import BasePermission


class IsLearner(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.groups.filter(
                name='Learner'
            ).exists()
        )


class IsInstructorOrAdmin(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and (
                user.is_superuser
                or user.groups.filter(
                    name='Instructor'
                ).exists()
            )
        )


class IsAdmin(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.is_superuser
        )
