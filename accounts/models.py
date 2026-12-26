from django.contrib.auth.models import User
from django.db import models


class Department(models.Model):
    code = models.CharField('院系编码', max_length=20, unique=True)
    name = models.CharField('院系名称', max_length=100)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    is_active = models.BooleanField('是否启用', default=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f'{self.code} - {self.name}'


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='关联用户',
    )
    number = models.CharField('学号/工号', max_length=20, unique=True)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='profiles',
        verbose_name='所属院系',
    )

    def __str__(self):
        return f'{self.number} - {self.user.username}'
