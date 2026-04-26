from django.forms import ModelForm
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from app.models import Landdetails,LandRegistration



class Land(ModelForm):
    helper = FormHelper()
    helper.form_method = 'POST'
    helper.add_input(Submit('btn_submit', 'Submit', css_class='btn btn-primary w-100'))
    helper.form_action = '/addland/'
    helper.form_id = 'p_form'
    helper.attrs = {'enctype': 'multipart/form-data'}
    tx_hash = forms.CharField(widget=forms.HiddenInput(), required=False)
    latitude = forms.FloatField(required=False, widget=forms.NumberInput(attrs={'step': 'any'}))
    longitude = forms.FloatField(required=False, widget=forms.NumberInput(attrs={'step': 'any'}))
    govt_valuation = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'readonly': 'readonly'}))
    class Meta:
        model = Landdetails
        fields = ['address','land_area','landmark','govt_valuation','cost_unit','photo','latitude','longitude']
        labels = {
            'photo': 'Add Document',
            'cost_unit': 'Asking Price (Rs)',
            'land_area': 'Land Area (sq ft)'
        }


class LandRegistrationForm(ModelForm):
    helper = FormHelper()
    helper.form_method = 'POST'
    helper.add_input(Submit('btn_submit', 'Submit', css_class='btn btn-primary w-100'))
    helper.form_action = '/add_registration/'
    helper.form_id = 'lr_form'
    class Meta:
        model = LandRegistration
        fields = "__all__"
        exclude = ['seller']

    def __init__(self, user_email, *args, **kwargs):
        super(LandRegistrationForm, self).__init__(*args, **kwargs)
        self.fields['land'].queryset = Landdetails.objects.filter(owner_email=user_email)
    
    