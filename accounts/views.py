import re

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProfileUpdateForm
from .models import Department, Profile
from .permissions import staff_required


def user_list(request):
    keyword = request.GET.get('keyword', '').strip()
    dept_code = request.GET.get('dept', '').strip()
    profiles = Profile.objects.filter(
        user__is_staff=False, user__is_superuser=False,
    ).order_by('user__username')
    if keyword:
        profiles = profiles.filter(user__username__icontains=keyword)
    if dept_code:
        profiles = profiles.filter(department__code=dept_code)
    departments = Department.objects.all().order_by('code')
    return render(request, 'accounts/user_list.html', {
        'profiles': profiles,
        'keyword': keyword,
        'dept_code': dept_code,
        'departments': departments,
    })


def user_detail(request, user_id):
    profile = get_object_or_404(
        Profile, user_id=user_id,
        user__is_staff=False, user__is_superuser=False,
    )
    return render(request, 'accounts/user_detail.html', {'profile': profile})


@staff_required
def user_create(request):
    username = first_name = number = department_id = error = ''
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        number = request.POST.get('number', '').strip().upper()
        department_id = request.POST.get('department_id', '').strip()
        password = request.POST.get('password', '')

        if not username or not number or not password.strip():
            error = '用户名、编号和密码不能为空。'
        elif not re.fullmatch(r'[\w.@+-]{1,150}', username):
            error = '用户名包含不允许的字符。'
        elif len(first_name) > 150 or len(number) > 20:
            error = '姓名或编号超过字段允许的长度。'
        elif User.objects.filter(username=username).exists():
            error = '用户名已存在。'
        elif Profile.objects.filter(number=number).exists():
            error = '学号/工号已存在。'
        elif not department_id.isdecimal():
            error = '请选择院系。'
        else:
            department = Department.objects.filter(
                pk=int(department_id), is_active=True,
            ).first()
            if department is None:
                error = '院系不存在或已停用。'
            else:
                new_user = User(username=username, first_name=first_name)
                try:
                    validate_password(password, user=new_user)
                except ValidationError as exc:
                    error = '；'.join(exc.messages)
                else:
                    try:
                        with transaction.atomic():
                            user = User.objects.create_user(
                                username=username, password=password,
                                first_name=first_name,
                            )
                            Profile.objects.create(
                                user=user, number=number, department=department,
                            )
                    except IntegrityError:
                        error = '用户名或编号已被占用，请检查后重试。'
                    else:
                        return redirect('accounts:user_detail', user_id=user.pk)

    departments = Department.objects.filter(is_active=True).order_by('code')
    return render(request, 'accounts/user_form.html', {
        'profile': None,
        'username': username,
        'first_name': first_name,
        'number': number,
        'department_id': int(department_id) if department_id.isdecimal() else None,
        'departments': departments,
        'error': error,
    })


@staff_required
def user_edit(request, user_id):
    profile = get_object_or_404(
        Profile, user_id=user_id,
        user__is_staff=False, user__is_superuser=False,
    )
    user = profile.user

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()  # Profile.number
                    user.first_name = form.cleaned_data['first_name']
                    user.save(update_fields=['first_name'])
            except IntegrityError:
                form.add_error(None, '保存失败：数据库约束发生冲突。')
            else:
                return redirect('accounts:user_detail', user_id=user.pk)
    else:
        form = ProfileUpdateForm(
            instance=profile, initial={'first_name': user.first_name},
        )

    return render(request, 'accounts/user_edit_form.html', {
        'profile': profile, 'form': form,
    })


@staff_required
@require_POST
def user_status(request, user_id):
    profile = get_object_or_404(
        Profile, user_id=user_id,
        user__is_staff=False, user__is_superuser=False,
    )
    user = profile.user
    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])
    return redirect('accounts:user_detail', user_id=user.pk)
