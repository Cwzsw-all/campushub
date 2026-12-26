import re

from django import forms

from .models import Department, Profile


class ProfileEditForm(forms.Form):
    first_name = forms.CharField(label='姓名', max_length=150, required=False)
    number = forms.CharField(label='学号/工号', max_length=20)

    def clean_number(self):
        number = self.cleaned_data['number'].upper()
        if ' ' in number:
            raise forms.ValidationError('编号中间不能包含空格。')
        return number


class DepartmentEditForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'is_active']
        labels = {'name': '院系名称', 'is_active': '是否启用'}


class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(label='姓名', max_length=150, required=False)

    class Meta:
        model = Profile
        fields = ['number']
        labels = {'number': '学号/工号'}

    def clean_number(self):
        number = self.cleaned_data['number'].upper()
        if not re.fullmatch(r'[A-Z0-9-]{3,20}', number):
            raise forms.ValidationError('编号需为3—20位字母、数字或短横线。')
        return number


class DepartmentCreateForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['code', 'name']
        labels = {'code': '院系编号', 'name': '院系名称'}

    def clean_code(self):
        code = self.cleaned_data['code'].upper()
        return code
