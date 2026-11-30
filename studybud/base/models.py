from django.db import models
from django.contrib.auth.models import User  # to use it in relationship with other models, this is the default built in user model used by django in the admin panel
# Create your models here.


class Topic(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name 

class Room(models.Model):
    host = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    participants = models.ManyToManyField(User, related_name='rooms_participating', blank=True)
    updated = models.DateTimeField(auto_now=True) # take snapshot for any time the instance of this model is updated 
    # auto now = true, any time we run the save method to the model this value will be updated automatically 
    # so this take snapshot of everytime we save that item
    created = models.DateTimeField(auto_now_add=True) # takes timestamp when we only save or creat that instance 
    # that's the diff between auto now add and auto now.
    class Meta:
        ordering = ['-updated', '-created']  # the - means descending order so the latest updated or created will be at the top
        
    def __str__(self):
        return self.name  # the methods starts and ends with __ are methonds used by python automatically, 
    # for example  __str__ is used by python to represent the isntance of a model.
    # python to represent the instance of this model, so every room will be displayed or represented by it's name, we can put
    # whatever what we want.


class Message(models.Model):
    user = models.ForeignKey(User, on_delete = models.CASCADE)
    room = models.ForeignKey(Room, on_delete = models.CASCADE)
    body = models.TextField()
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta: 
        ordering = ['-updated', '-created'] 
    def __str__(self):
        return self.body[0:50]