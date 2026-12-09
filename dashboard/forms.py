from django import forms

from events.models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event

        fields = [
            "title",
            "event_date",
            "event_time",
            "category",
            "organizer",
            "venue",
            "description",
        ]

        labels = {
            "title": "Название",
            "event_date": "Дата",
            "event_time": "Время",
            "category": "Категория",
            "organizer": "Организатор",
            "venue": "Площадка",
            "description": "Описание",
        }

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": (
                        "Название мероприятия"
                    ),
                },
            ),

            "event_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                },
                format="%Y-%m-%d",
            ),

            "event_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                },
                format="%H:%M",
            ),

            "category": forms.Select(
                attrs={
                    "class": "form-control",
                },
            ),

            "organizer": forms.Select(
                attrs={
                    "class": "form-control",
                },
            ),

            "venue": forms.Select(
                attrs={
                    "class": "form-control",
                },
            ),

            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                    "placeholder": (
                        "Описание мероприятия"
                    ),
                },
            ),
        }


class DashboardSearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите запрос",
            },
        ),
    )

    status = forms.CharField(
        required=False,
        widget=forms.HiddenInput(),
    )