from django.conf import settings
from django.db import models


STATUS_PENDING = 'pending'
STATUS_PROCESSING = 'processing'
STATUS_DONE = 'done'

STATUS_CHOICES = [
    (STATUS_PENDING, '待处理'),
    (STATUS_PROCESSING, '处理中'),
    (STATUS_DONE, '已办结'),
]

STATUS_FLOW = {
    STATUS_PENDING: (STATUS_PROCESSING,),
    STATUS_PROCESSING: (STATUS_DONE,),
}


class Suggestion(models.Model):
    title = models.CharField('标题', max_length=200)
    content = models.TextField('内容')
    submitter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='suggestions',
        verbose_name='提交者',
    )
    department = models.ForeignKey(
        'accounts.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='suggestions',
        verbose_name='所属院系',
    )
    status = models.CharField('办理状态', max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    result = models.TextField('处理结果', blank=True, default='')
    created_at = models.DateTimeField('提交时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.get_status_display()}'


class SuggestionComment(models.Model):
    suggestion = models.ForeignKey(
        Suggestion,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='所属建议',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='suggestion_comments',
        verbose_name='评论者',
    )
    content = models.TextField('评论内容')
    created_at = models.DateTimeField('评论时间', auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.author.username} -> {self.suggestion.title}'


class SuggestionAction(models.Model):
    suggestion = models.ForeignKey(
        Suggestion,
        on_delete=models.CASCADE,
        related_name='actions',
        verbose_name='所属建议',
    )
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='suggestion_actions',
        verbose_name='操作者',
    )
    old_status = models.CharField('原状态', max_length=20, blank=True)
    new_status = models.CharField('新状态', max_length=20, blank=True)
    remark = models.CharField('备注', max_length=300, blank=True)
    created_at = models.DateTimeField('操作时间', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.suggestion_id}: {self.old_status}->{self.new_status}'
