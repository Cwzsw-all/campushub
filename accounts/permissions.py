from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def is_admin(user):
    """管理员：is_staff 或 is_superuser。"""
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def staff_required(view_func):
    """仅管理员可访问；未登录先跳转登录，已登录但非管理员返回 403。"""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not is_admin(request.user):
            raise PermissionDenied('只有管理员可以执行该操作。')
        return view_func(request, *args, **kwargs)
    return _wrapped
