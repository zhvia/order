from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadSelf(BasePermission):
    def has_permission(self, request, view):
        # 所有登录用户可 GET
        if request.method in SAFE_METHODS:
            return request.user.is_authenticated

        # 非 GET：只有管理员
        return request.user.is_superuser

    def has_object_permission(self, request, view, obj):
        # 管理员所有权限
        if request.user.is_superuser:
            return True

        # 普通员工只能看自己
        return hasattr(request.user, 'employee') and obj.user == request.user