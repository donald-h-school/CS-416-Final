import os
from django.conf import settings
from django.shortcuts import render
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
import requests
from datetime import datetime
from django.shortcuts import redirect
from .forms import ReviewForm
from .models import Review
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest

# Create your views here.
def home(request):
    context = {'event': [], 'status': 'idle'}
    if (request.user.is_authenticated):
        context['username'] = request.user.username
    return render(request, 'home.html', context)

def search(request):
    if request.method == 'GET':
        genre = request.GET.get('genre')
        city = request.GET.get('city')
        response = requests.get('https://app.ticketmaster.com/discovery/v2/events.json', params={
            'city': city,
            'classificationName': genre,
            'apikey': settings.TICKETMASTER_API_KEY  # Use API key from settings
        })

        if response.status_code == 200:
            data = response.json()
            unformatted = data.get('_embedded', {}).get('events', [])
            events = list(map(fmt, unformatted))
            status = 'success'
        else:
            events = []
            status = 'error'
        context = {'event': events, 'status': status}
    else:
        context = {'event': []}

    if (request.user.is_authenticated):
        context['username'] = request.user.username
    return render(request, 'home.html', context)

def reviews(request, event_id):
    response = requests.get(f'https://app.ticketmaster.com/discovery/v2/events/{event_id}.json', params={
        'apikey': settings.TICKETMASTER_API_KEY
    })

    if response.status_code == 200:
        event = response.json()
        formatted_event = fmt(event)
        context = {'status': 'success', 'event': formatted_event}
    else:
        context = {'status': 'error', 'error': 'Event not found.'}

    matching_reviews = Review.objects.filter(event_id=event_id)
    context['reviews'] = matching_reviews

    if (request.user.is_authenticated):
        context['username'] = request.user.username
    return render(request, 'reviews.html', context)
    #user: test2, pass: qT2V2z32E{x@
    #user: test3, pass: rK9043-<A=E"
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'logging_in': True, 'form': form})

def _login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {'logging_in': True, 'error': 'Invalid username or password.'})
    return render(request, 'login.html', {'logging_in': True})

def _logout(request):
    logout(request)
    return redirect('home')

@login_required
def submit_review(request, event_id):
    if request.method == 'POST':
        comment = request.POST.get('review')
        if not comment:
            return HttpResponseBadRequest("Comment is required.")

        # Create and save the review
        Review.objects.create(
            event_id=event_id,
            username=request.user.username,
            comment=comment
        )
        return redirect(f'/reviews/{event_id}/')
    return HttpResponseBadRequest("Invalid request method.")

@login_required
def edit_review(request, event_id, review_id):
    if request.method == 'POST':
        comment = request.POST.get('review')
        if not comment:
            return HttpResponseBadRequest("Comment is required.")

        try:
            review = Review.objects.get(review_id=review_id, username=request.user.username)
        except Review.DoesNotExist:
            return HttpResponseBadRequest("Review not found or you do not have permission to edit this review.")

        review.comment = comment
        review.save()
        return redirect(f'/reviews/{event_id}/')
    else:
        response = requests.get(f'https://app.ticketmaster.com/discovery/v2/events/{event_id}.json', params={
            'apikey': settings.TICKETMASTER_API_KEY
        })

        if response.status_code == 200:
            event = response.json()
            formatted_event = fmt(event)
            context = {'status': 'success', 'event': formatted_event}
        else:
            context = {'status': 'error', 'error': 'Event not found.'}

        matching_reviews = Review.objects.filter(event_id=event_id)
        context['reviews'] = matching_reviews

        if (request.user.is_authenticated):
            context['username'] = request.user.username

        context['edit_review_id'] = review_id
        return render(request, 'reviews.html', context)
    
@login_required
def delete_review(request, review_id):
    try:
        review = Review.objects.get(review_id=review_id, username=request.user.username)
    except Review.DoesNotExist:
        return HttpResponseBadRequest("Review not found or you do not have permission to delete this review.")

    event_id = review.event_id
    review.delete()
    return redirect(f'/reviews/{event_id}/')

def fmt(event):
    local_date = event.get('dates', {}).get('start', {}).get('localDate', '')
    local_time = event.get('dates', {}).get('start', {}).get('localTime', '')

    # Format the date with shorthand weekday
    if local_date:
        try:
            formatted_date = datetime.strptime(local_date, '%Y-%m-%d').strftime('%a, %B %-d')
        except ValueError:
            formatted_date = 'Unknown Date'
    else:
        formatted_date = 'Unknown Date'

    # Format the time
    if local_time:
        try:
            formatted_time = datetime.strptime(local_time, '%H:%M:%S').strftime('%-I:%M %p')
        except ValueError:
            formatted_time = 'Unknown Time'
    else:
        formatted_time = 'Unknown Time'

    return {
        'id': event.get('id', '0'),  # Ensure the event ID is included
        'name': event.get('name', 'Unknown Event'),
        'src': event.get('images', [{}])[0].get('url', ''),
        'venueName': event.get('_embedded', {}).get('venues', [{}])[0].get('name', 'Unknown Venue'),
        'venueAddress': event.get('_embedded', {}).get('venues', [{}])[0].get('address', {}).get('line1', 'Unknown Address'),
        'venueCity': event.get('_embedded', {}).get('venues', [{}])[0].get('city', {}).get('name', 'Unknown City'),
        'venueState': event.get('_embedded', {}).get('venues', [{}])[0].get('state', {}).get('name', 'Unknown State'),
        'date': formatted_date,
        'time': formatted_time,
        'url': event.get('url', '#'),
    }