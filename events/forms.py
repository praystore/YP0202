from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Event, Participant, Registration, Speaker


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'uk-input'}))
    phone = forms.CharField(max_length=20, required=True,
                            widget=forms.TextInput(attrs={'class': 'uk-input', 'placeholder': '+7 (999) 123-45-67'}))
    first_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'uk-input'}))
    last_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'uk-input'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'uk-input'})
        self.fields['password1'].widget.attrs.update({'class': 'uk-input'})
        self.fields['password2'].widget.attrs.update({'class': 'uk-input'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            Participant.objects.create(
                user=user,
                phone=self.cleaned_data['phone']
            )
        return user


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'location', 'max_participants', 'price', 'status', 'speakers',
                  'image']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'uk-input'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'uk-textarea'}),
            'title': forms.TextInput(attrs={'class': 'uk-input'}),
            'location': forms.TextInput(attrs={'class': 'uk-input'}),
            'max_participants': forms.NumberInput(attrs={'class': 'uk-input'}),
            'price': forms.NumberInput(attrs={'class': 'uk-input'}),
            'status': forms.Select(attrs={'class': 'uk-select'}),
            'speakers': forms.SelectMultiple(attrs={'class': 'uk-select'}),
        }


class SearchForm(forms.Form):
    search = forms.CharField(required=False, label='Поиск',
                             widget=forms.TextInput(attrs={'placeholder': 'Поиск...', 'class': 'uk-input'}))
    date_from = forms.DateField(required=False, label='Дата от',
                                widget=forms.DateInput(attrs={'type': 'date', 'class': 'uk-input'}))
    date_to = forms.DateField(required=False, label='Дата до',
                              widget=forms.DateInput(attrs={'type': 'date', 'class': 'uk-input'}))
    status = forms.ChoiceField(required=False, choices=[('', 'Все')] + Event.STATUS_CHOICES, label='Статус',
                               widget=forms.Select(attrs={'class': 'uk-select'}))
    price_max = forms.DecimalField(required=False, label='Цена до', min_value=0,
                                   widget=forms.NumberInput(attrs={'class': 'uk-input'}))