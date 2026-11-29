from django import forms

from .models import Article, ArticleComment


class ArticleCommentForm(forms.ModelForm):
    class Meta:
        model = ArticleComment
        fields = ['content']
        labels = {'content': ''}
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Напишите комментарий…',
            }),
        }


class MultipleFileInput(forms.ClearableFileInput):
    """Стандартный FileInput умеет принимать только один файл — разрешаем несколько."""
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """Поле для нескольких картинок: проверяет каждую и возвращает список файлов."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(file, initial) for file in data]
        return [single_clean(data, initial)] if data else []


class ArticleForm(forms.ModelForm):
    # Дополнительное поле (его нет в модели Article): фото для галереи поста
    gallery = MultipleImageField(required=False, label='Фото для галереи',
                                 help_text='Можно выбрать несколько файлов сразу')

    class Meta:
        model = Article
        fields = ['name', 'category', 'short_description', 'full_description', 'preview']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control form-control-lg',
                                           'placeholder': 'Заголовок поста'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'short_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                       'placeholder': 'Пара предложений — увидят в карточке'}),
            'full_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 10,
                                                      'placeholder': 'Полный текст поста'}),
            'preview': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
