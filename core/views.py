from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from accounts.forms import DepartmentCreateForm, DepartmentEditForm
from accounts.models import Department
from accounts.permissions import staff_required


VISITOR_NAMES = []


def home(request):
    return render(request, 'core/home.html')


def about(request):
    return render(request, 'core/about.html')


def department_list(request):
    keyword = request.GET.get('keyword', '').strip()
    active_only = request.GET.get('active') == '1'
    departments = Department.objects.all()
    if keyword:
        departments = departments.filter(name__icontains=keyword)
    if active_only:
        departments = departments.filter(is_active=True)
    return render(request, 'core/department_list.html', {
        'departments': departments,
        'keyword': keyword,
        'active_only': active_only,
    })


def department_detail(request, department_id):
    department = get_object_or_404(Department, pk=department_id)
    return render(request, 'core/department_detail.html', {
        'department': department,
    })


@staff_required
def department_create(request):
    if request.method == 'POST':
        form = DepartmentCreateForm(request.POST)
        if form.is_valid():
            dept = form.save()
            return redirect('core:department_detail', department_id=dept.pk)
    else:
        form = DepartmentCreateForm()
    return render(request, 'core/department_form.html', {'form': form})


@staff_required
def department_edit(request, department_id):
    department = get_object_or_404(Department, pk=department_id)
    if request.method == 'POST':
        form = DepartmentEditForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            return redirect('core:department_detail', department_id=department.pk)
    else:
        form = DepartmentEditForm(instance=department)
    return render(request, 'core/department_edit_form.html', {
        'department': department,
        'form': form,
    })


@staff_required
def department_delete(request, department_id):
    department = get_object_or_404(Department, pk=department_id)
    error = ''
    if request.method == 'POST':
        try:
            department.delete()
        except ProtectedError:
            error = '已有用户资料关联该院系，不能删除。'
        else:
            return redirect('core:department_list')
    return render(request, 'core/department_confirm_delete.html', {
        'department': department,
        'error': error,
    })


def visitor_register(request):
    if request.method == 'POST':
        visitor_name = request.POST.get('visitor_name', '').strip()
        if visitor_name:
            VISITOR_NAMES.append(visitor_name)
        return redirect('core:visitor_register')
    context = {'visitor_names': VISITOR_NAMES}
    return render(request, 'core/visitor_register.html', context)

