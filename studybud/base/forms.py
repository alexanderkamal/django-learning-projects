from django.forms import ModelForm
from .models import Room  

class RoomForm(ModelForm):
    class Meta:
        model = Room
        fields = '__all__'    #OR ['name', 'description']  # specify the fields you want in the form
        exclude = ['host', 'participants']  # to exclude some fields from the form