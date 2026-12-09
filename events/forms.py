from django import forms

from .models import Category, Review


class EventFilterForm(forms.Form):
    query = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": (
                    "Название, площадка "
                    "или организатор"
                ),
            },
        ),
    )

    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        label="Категория",
        empty_label="Все категории",
        widget=forms.Select(
            attrs={
                "class": "form-control",
            },
        ),
    )

    city = forms.CharField(
        required=False,
        label="Город",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Например, Алматы",
            },
        ),
    )

    date_from = forms.DateField(
        required=False,
        label="Дата от",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            },
        ),
    )

    date_to = forms.DateField(
        required=False,
        label="Дата до",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            },
        ),
    )


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review

        fields = [
            "rating",
            "comment",
        ]

        labels = {
            "rating": "Оценка",
            "comment": "Комментарий",
        }

        widgets = {
            "rating": forms.Select(
                choices=[
                    (5, "5 — Отлично"),
                    (4, "4 — Хорошо"),
                    (3, "3 — Нормально"),
                    (2, "2 — Плохо"),
                    (1, "1 — Очень плохо"),
                ],
                attrs={
                    "class": "form-control",
                },
            ),

            "comment": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 5,
                    "placeholder": (
                        "Поделитесь впечатлениями"
                    ),
                },
            ),
        }

    def clean_rating(self):
        rating = self.cleaned_data["rating"]

        if rating < 1 or rating > 5:
            raise forms.ValidationError(
                "Оценка должна быть от 1 до 5."
            )

        return rating