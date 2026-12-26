from django import forms

from .models import Suggestion, SuggestionComment


class SuggestionForm(forms.ModelForm):
    class Meta:
        model = Suggestion
        fields = ['title', 'content']
        labels = {'title': '标题', 'content': '内容'}
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6}),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('标题不能为空。')
        return title

    def clean_content(self):
        content = self.cleaned_data['content'].strip()
        if not content:
            raise forms.ValidationError('内容不能为空。')
        return content


class CommentForm(forms.ModelForm):
    class Meta:
        model = SuggestionComment
        fields = ['content']
        labels = {'content': '留言'}
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': '发表你的看法…'}),
        }
