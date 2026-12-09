from django import forms

from events.models import EventSeat

from .models import Payment


class CheckoutForm(forms.Form):
    event_seat_id = forms.IntegerField(
        widget=forms.HiddenInput(),
    )

    payment_method = forms.ChoiceField(
        label="Способ оплаты",
        choices=Payment.METHOD_CHOICES,
        initial=Payment.METHOD_KASPI,
        widget=forms.RadioSelect(),
    )

    accept_terms = forms.BooleanField(
        label=(
            "Я проверил мероприятие, "
            "дату и выбранное место"
        ),
        required=True,
    )

    def clean_event_seat_id(self):
        event_seat_id = self.cleaned_data[
            "event_seat_id"
        ]

        event_seat = (
            EventSeat.objects
            .filter(
                event_seat_id=event_seat_id,
            )
            .select_related(
                "event",
                "seat",
                "seat__venue",
            )
            .first()
        )

        if event_seat is None:
            raise forms.ValidationError(
                "Выбранное место не найдено."
            )

        if event_seat.status != EventSeat.STATUS_FREE:
            raise forms.ValidationError(
                "Это место уже занято."
            )

        return event_seat_id