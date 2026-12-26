from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import PhotoCommentForm, PhotoForm
from .models import Photo, PhotoReaction


def photo_list(request):
    photos = Photo.objects.annotate(
        like_count=Count('reactions', filter=Q(reactions__kind=PhotoReaction.LIKE)),
        fav_count=Count('reactions', filter=Q(reactions__kind=PhotoReaction.FAVORITE)),
    )
    liked_ids, faved_ids = set(), set()
    if request.user.is_authenticated:
        liked_ids = set(PhotoReaction.objects.filter(
            user=request.user, kind=PhotoReaction.LIKE,
        ).values_list('photo_id', flat=True))
        faved_ids = set(PhotoReaction.objects.filter(
            user=request.user, kind=PhotoReaction.FAVORITE,
        ).values_list('photo_id', flat=True))
    return render(request, 'campusview/photo_list.html', {
        'photos': photos,
        'liked_ids': liked_ids,
        'faved_ids': faved_ids,
    })


def photo_detail(request, photo_id):
    photo = get_object_or_404(Photo, pk=photo_id)
    liked = faved = False
    if request.user.is_authenticated:
        liked = PhotoReaction.objects.filter(
            photo=photo, user=request.user, kind=PhotoReaction.LIKE,
        ).exists()
        faved = PhotoReaction.objects.filter(
            photo=photo, user=request.user, kind=PhotoReaction.FAVORITE,
        ).exists()
    return render(request, 'campusview/photo_detail.html', {
        'photo': photo,
        'comment_form': PhotoCommentForm(),
        'like_count': photo.reactions.filter(kind=PhotoReaction.LIKE).count(),
        'fav_count': photo.reactions.filter(kind=PhotoReaction.FAVORITE).count(),
        'liked': liked,
        'faved': faved,
    })


@login_required
def photo_create(request):
    if request.method == 'POST':
        form = PhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.uploader = request.user
            photo.save()
            return redirect('campusview:photo_detail', photo_id=photo.pk)
    else:
        form = PhotoForm()
    return render(request, 'campusview/photo_form.html', {'form': form})


@login_required
@require_POST
def comment_create(request, photo_id):
    photo = get_object_or_404(Photo, pk=photo_id)
    form = PhotoCommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.photo = photo
        comment.author = request.user
        comment.save()
    return redirect('campusview:photo_detail', photo_id=photo.pk)


@login_required
@require_POST
def photo_react(request, photo_id, kind):
    """切换点赞/收藏状态，同一用户同一照片同一类型只保留一条。"""
    if kind not in (PhotoReaction.LIKE, PhotoReaction.FAVORITE):
        return redirect('campusview:photo_list')

    photo = get_object_or_404(Photo, pk=photo_id)
    reaction = PhotoReaction.objects.filter(
        photo=photo, user=request.user, kind=kind,
    ).first()
    if reaction:
        reaction.delete()
    else:
        PhotoReaction.objects.create(photo=photo, user=request.user, kind=kind)

    return redirect(request.META.get('HTTP_REFERER') or 'campusview:photo_list')
