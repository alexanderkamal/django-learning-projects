from django.shortcuts import render, redirect   # handling templates (html &  css)
from django.http import HttpResponse  #handling httpresponse  # this was trial before creating template
from .models import Room, Topic, Message
from .forms import RoomForm
from django.db.models import Q # to use complex queries with OR conditions
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.utils.timesince import timesince
from datetime import timedelta

# Create your views here.

# we added the base app inside installed apps in the settings file in our project to link
# to link between our base app and our project

# rooms = [
#     {'id':1, 'name': 'Lets Learn Python'},
#     {'id':2, 'name': 'Java room'},               # this was trial before creating Room model in database
#     {'id':3, 'name': 'Machine Learning'},
# ]
login_encourage = "Please login to access more features like creating rooms, chatting, viewing Recent Activity, etc."
def LoginPage(request):

    page = 'login'
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        # try:
        #     user = User.objects.get(username=username)
        # except:
        #     messages.error(request, 'User does not exist')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Wrong Username OR Password')
    context = {'page': page}
    return render(request, 'base/login_register.html', context)


def RegisterPage(request):
    if request.user.is_authenticated:
        return redirect('home')
    page = 'register'
    form = UserCreationForm()
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False) # the commit = False is to not save the user yet to database (not inserted in database but it's created in memory) so that we can modify it (make username lowercase before saving) 
            user.username = user.username.lower()
            user.save()
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'An error occurred during registration')
    context = {'page': page, 'form': form}
    return render(request, 'base/login_register.html', context)

def LogoutUser(request):
    logout(request)
    return redirect('home')


def home(request):
    filtered_topic = request.GET.get('topic') if request.GET.get('topic') != None else ''
    search = request.GET.get('search') if request.GET.get('search') != None else ''
    rooms = Room.objects.filter(Q(topic__name__icontains = filtered_topic) & 
                                (Q(name__icontains = search) | Q(description__icontains = search) | Q(topic__name__icontains=search)))  # filtering rooms by topic name containing the q value from the url
    # rooms = Room.objects.all() ths was trial before putting filtering by topic
    rooms_count = rooms.count()
    topics = Topic.objects.all()
    if request.user.is_authenticated:
        room_messages = Message.objects.filter(Q(room__in= rooms) & (Q(room__host= request.user) | Q(room__participants= request.user))).exclude(user=request.user)  # recent activity section filtering messages by room topic name containing the search value
    else:
        room_messages = Message.objects.none()  # empty queryset if user is not authenticated

    context = {'rooms': rooms, 'topics': topics, 'filtered_topic': filtered_topic, 'search': search, 'rooms_count': rooms_count, 'room_messages': room_messages, 'login_encourage': login_encourage}
    return render(request, 'base/home.html', context)  # we added path of templates folder inside urls in settings.py

@login_required(login_url='login')
def room(request, pk):
    # room_pk = None
    # for room in rooms:
    #     if room['id'] == int(pk):         # this was trial before creating Room model in database
    #         room_pk = room
    # context = {'room': room_pk}
    room = Room.objects.filter(id = pk).first() # the reason for using this not Room.objects.get(id = pk) is that this return none if room 
    # doesn't exist so if someone typed in the url an id that doesn't exist it will give him room not found as this is the condition in the
    # room.html template 
    if room:
        room_messages = room.message_set.all()  # to get all the messages related to this room using the related name message_set
        participants = room.participants.all()  # to get all participants of the room
    else:
        return HttpResponse('Room not found')
    if request.method == 'POST':
        message_body = request.POST.get('post-message-body').strip() # strip to remove leading and trailing whitespace this is to avoid posting empty messages with spaces
        if message_body:  # only create message if message_body is not empty, this is a proffessional way to handle form validation on the server side (backend) -- even if we have required attribute in the html form field, because client side validation can be bypassed. -chatgpt
            room.message_set.create(
                user = request.user,
                body = message_body
            )
            room.participants.add(request.user)  # add the user to the participants many to many field of the room
            return redirect('room', pk=room.id)  # redirect to the same room page after posting the message to avoid resubmission on refresh. following the post redirect get pattern (PRG pattern) which is a common web development practice to prevent duplicate form submissions.
        else:
            messages.error(request, 'Message cannot be empty')
            return redirect('room', pk=room.id)
    context = {'room': room, 'room_messages': room_messages, 'participants': participants}
    return render(request, 'base/room.html', context)

# def homehttp(request):                  #trial using http response
#     return HttpResponse('http response: Home Page')

# def roomhttp(request):                  #trial using http response
#     return HttpResponse('http response: ROOM')

@login_required(login_url='login')
def createRoom(request):
    form = RoomForm()
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            room = form.save(commit=False) # commit false to not save yet to database so that we can add host before saving
            room.host = request.user
            room.save()
            return redirect('home')
    context = {'form': RoomForm()}
    return render(request, 'base/room_form.html', context)


@login_required(login_url='login')
def updateRoom(request, pk):
    room = Room.objects.get(id=pk)
    form = RoomForm(instance=room)

    if request.user != room.host:
        return HttpResponse('You are not allowed here!!')

    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect('home')
    context = {'form': form}
    return render(request, 'base/room_form.html', context) 


@login_required(login_url='login')
def deleteRoom(request, pk):
    room = Room.objects.get(id=pk)

    if request.user != room.host:
        return HttpResponse('You are not allowed here!!')

    if request.method == 'POST':
        room.delete()
        return redirect('home')
    context = {'obj': room}
    return render(request, 'base/delete.html', context)

@login_required(login_url='login')
def deleteMessage(request, pk):
    message = Message.objects.get(id=pk)

    if request.user != message.user:
        return HttpResponse('You are not allowed here!!')
    
    if message.updated - message.created > timedelta(seconds=1):
        return HttpResponse('You cannot delete a message that has already been edited!!')
    
    if request.method == 'POST':
        message.body = ""
        message.body = f"🗑️ message deleted by user 🗑️"
        message.save()
        return redirect('room', pk=message.room.id)
    context = {'obj': message}
    return render(request, 'base/delete.html', context)

def userProfile(request, pk):
    user = User.objects.get(id=pk)
    rooms = Room.objects.filter(Q(host=user) | Q(participants=user) ).distinct() # get all rooms where the user is host or participant
    room_messages = user.message_set.all()  # get all messages created by this user
    topics = Topic.objects.filter(room__in=rooms).distinct()  # get all topics of the rooms created by this user
    rooms_count = rooms.count()
    context = {'user': user, 'rooms': rooms, 'room_messages': room_messages, 'topics': topics, 'rooms_count': rooms_count, 'login_encourage': login_encourage}
    return render(request, 'base/profile.html', context)
