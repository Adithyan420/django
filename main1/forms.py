from django import forms 
from.models import *
class prdct_form (forms.ModelForm):
    class Meta:
        model=prdct_tbl
        fields= ['name','price','desp','image']