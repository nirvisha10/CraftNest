from django import forms
from .models import UserProfile


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = [
            "address",
            "phone_no",
            "image",
            "county",
            "state",
            "city",
        ]

        labels = {
            "county": "Country",
            "phone_no": "Phone Number",
            "image": "Profile Image",
        }

        widgets = {
            "address": forms.Textarea(attrs={"rows": 3}),
            "phone_no": forms.TextInput(
                attrs={"placeholder": "Enter phone number"}
            ),
        }

    def clean(self):
        data = super().clean()
        country = data.get("county")
        state = data.get("state")
        city = data.get("city")

        if country and state and state.County_id != country.id:
            self.add_error("state", "Select a state in this country.")

        if state and city and city.State_id != state.id:
            self.add_error("city", "Select a city in this state.")

        return data