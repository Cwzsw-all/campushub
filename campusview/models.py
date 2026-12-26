from django.conf import settings
from django.db import models


class Photo(models.Model):
    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='campus_photos',
        verbose_name='发布者',
    )
    image = models.ImageField('照片', upload_to='campus_photos/%Y/%m/')
    caption = models.CharField('说明', max_length=200, blank=True, default='')
    created_at = models.DateTimeField('发布时间', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.uploader.username} - {self.caption or self.pk}'


class PhotoComment(models.Model):
    photo = models.ForeignKey(
        Photo,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='所属照片',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='photo_comments',
        verbose_name='评论者',
    )
    content = models.TextField('评论内容')
    created_at = models.DateTimeField('评论时间', auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.author.username} -> {self.photo_id}'


class PhotoReaction(models.Model):
    LIKE = 'like'
    FAVORITE = 'favorite'
    KIND_CHOICES = [
        (LIKE, '点赞'),
        (FAVORITE, '收藏'),
    ]

    photo = models.ForeignKey(
        Photo,
        on_delete=models.CASCADE,
        related_name='reactions',
        verbose_name='所属照片',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='photo_reactions',
        verbose_name='用户',
    )
    kind = models.CharField('类型', max_length=20, choices=KIND_CHOICES)
    created_at = models.DateTimeField('操作时间', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['photo', 'user', 'kind'], name='unique_photo_reaction',
            ),
        ]

    def __str__(self):
        return f'{self.user.username} {self.kind} {self.photo_id}'
