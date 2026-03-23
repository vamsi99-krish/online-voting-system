from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Voter

class VoterCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Voter
        fields = ('username', 'email', 'phone_number')

class OTPVerifyForm(forms.Form):
    otp = forms.CharField(max_length=6, label="Enter the 6-digit OTP", widget=forms.TextInput(attrs={'placeholder': '123456', 'autocomplete': 'off'}))
