from django import forms

from .models import Photo, PhotoComment


class PhotoForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ['image', 'caption']
        labels = {'image': '选择照片', 'caption': '照片说明'}
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': '给照片写一句说明（可选）'}),
        }


class PhotoCommentForm(forms.ModelForm):
    class Meta:
        model = PhotoComment
        fields = ['content']
        labels = {'content': '评论'}
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': '说点什么…'}),
        }

    def clean_content(self):
        content = self.cleaned_data['content'].strip()
        if not content:
            raise forms.ValidationError('评论内容不能为空。')
        return content
