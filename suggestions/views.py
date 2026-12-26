from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import Profile
from .forms import CommentForm, SuggestionForm
from .models import (
    STATUS_FLOW, STATUS_PENDING, STATUS_PROCESSING, STATUS_DONE,
    Suggestion, SuggestionAction, SuggestionComment,
)


def _is_manager(user):
    return user.is_authenticated and (
        user.is_superuser
        or user.is_staff
        or Group.objects.filter(name='建议管理员', user=user).exists()
    )


def suggestion_list(request):
    keyword = request.GET.get('keyword', '').strip()
    suggestions = Suggestion.objects.all()
    if keyword:
        suggestions = suggestions.filter(title__icontains=keyword)
    return render(request, 'suggestions/suggestion_list.html', {
        'suggestions': suggestions,
        'keyword': keyword,
    })


def suggestion_detail(request, suggestion_id):
    suggestion = get_object_or_404(Suggestion, pk=suggestion_id)
    is_manager = _is_manager(request.user)
    can_change = (
        is_manager
        and request.user.is_authenticated
        and suggestion.status in STATUS_FLOW
    )
    comment_form = CommentForm()
    return render(request, 'suggestions/suggestion_detail.html', {
        'suggestion': suggestion,
        'comment_form': comment_form,
        'is_manager': is_manager,
        'can_change': can_change,
        'next_statuses': STATUS_FLOW.get(suggestion.status, ()),
    })


@login_required
def suggestion_create(request):
    if request.method == 'POST':
        form = SuggestionForm(request.POST)
        if form.is_valid():
            suggestion = form.save(commit=False)
            suggestion.submitter = request.user
            try:
                profile = Profile.objects.get(user=request.user)
                suggestion.department = profile.department
            except Profile.DoesNotExist:
                suggestion.department = None
            with transaction.atomic():
                suggestion.save()
                SuggestionAction.objects.create(
                    suggestion=suggestion, operator=request.user,
                    new_status=suggestion.status, remark='提交建议',
                )
            return redirect('suggestions:suggestion_detail', suggestion_id=suggestion.pk)
    else:
        form = SuggestionForm()
    return render(request, 'suggestions/suggestion_form.html', {
        'form': form,
    })


@login_required
def my_suggestions(request):
    suggestions = Suggestion.objects.filter(submitter=request.user)
    return render(request, 'suggestions/my_suggestions.html', {
        'suggestions': suggestions,
    })


@login_required
@require_POST
def comment_create(request, suggestion_id):
    suggestion = get_object_or_404(Suggestion, pk=suggestion_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.suggestion = suggestion
        comment.author = request.user
        comment.save()
    return redirect('suggestions:suggestion_detail', suggestion_id=suggestion.pk)


@login_required
@require_POST
def suggestion_status_change(request, suggestion_id):
    if not _is_manager(request.user):
        return redirect('suggestions:suggestion_detail', suggestion_id=suggestion_id)
    suggestion = get_object_or_404(Suggestion, pk=suggestion_id)
    new_status = request.POST.get('new_status', '').strip()
    remark = request.POST.get('remark', '').strip()

    allowed = STATUS_FLOW.get(suggestion.status, ())
    if new_status not in allowed:
        return redirect('suggestions:suggestion_detail', suggestion_id=suggestion_id)

    if new_status == STATUS_DONE:
        result = request.POST.get('result', '').strip()
        if not result:
            return redirect('suggestions:suggestion_detail', suggestion_id=suggestion_id)
        suggestion.result = result

    old_status = suggestion.status
    with transaction.atomic():
        suggestion.status = new_status
        suggestion.save(update_fields=['status', 'result'])
        SuggestionAction.objects.create(
            suggestion=suggestion, operator=request.user,
            old_status=old_status, new_status=new_status, remark=remark,
        )
    return redirect('suggestions:suggestion_detail', suggestion_id=suggestion.pk)
