from datetime import date, time

import requests
from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import SavedEventForm, SavedEventNotesForm
from .models import SavedEvent

# Create your views here.

API_URL = "https://app.ticketmaster.com/discovery/v2/events.json"


def index(request):
    context = {
        'classification': request.GET.get('classification', '').strip(),
        'city': request.GET.get('city', '').strip(),
        'error': None,
        'message': None,
        'events': [],
        'saved_ids': set(SavedEvent.objects.values_list('event_id', flat=True)),
    }

    # Only validate and search once the form has been submitted
    if 'classification' not in request.GET and 'city' not in request.GET:
        return render(request, 'index.html', context)

    classification = context['classification']
    city = context['city']

    if classification == "" and city == "":
        context['error'] = "Search term and city cannot be empty. Please enter a search term and a city."
    elif classification == "":
        context['error'] = "Search term cannot be empty. Please enter a search term."
    elif city == "":
        context['error'] = "City cannot be empty. Please enter a city."
    else:
        events, message = search_events(classification, city)
        context['events'] = events
        context['message'] = message

    return render(request, 'index.html', context)


def search_events(classification, city):
    params = {
        'classificationName': classification,
        'city': city,
        'sort': 'date,asc',
        'apikey': settings.TICKETMASTER_API_KEY,
    }

    try:
        response = requests.get(API_URL, params=params, timeout=10)
    except requests.RequestException as err:
        print("Ticketmaster request failed:", err)
        return [], "Sorry Something went wrong while contacting Ticketmaster. Please try again later."

    if response.status_code == 401:
        return [], "Sorry The Ticketmaster API key is invalid or missing."
    if response.status_code == 429:
        return [], "Sorry Too many requests were made. Please wait a moment and try again."
    if not response.ok:
        print("Ticketmaster request failed:", response.status_code, response.text)
        return [], "Sorry Something went wrong while contacting Ticketmaster. Please try again later."

    json = response.json()
    raw_events = json.get('_embedded', {}).get('events', [])
    if len(raw_events) == 0:
        return [], "Sorry No results were found for the entered search term and city."

    return [parse_event(event) for event in raw_events], None


def get_best_image(images):
    if not images:
        return ""
    best = images[0]
    for image in images[1:]:
        if image.get('width', 0) * image.get('height', 0) > best.get('width', 0) * best.get('height', 0):
            best = image
    return best.get('url', "")


def parse_date(start):
    try:
        return date.fromisoformat(start['localDate'])
    except (KeyError, TypeError, ValueError):
        return None


def parse_time(start):
    try:
        return time.fromisoformat(start['localTime'])
    except (KeyError, TypeError, ValueError):
        return None


def parse_event(event):
    venues = event.get('_embedded', {}).get('venues', [])
    venue = venues[0] if venues else {}
    start = event.get('dates', {}).get('start')

    return {
        'event_id': event.get('id', ""),
        'name': event.get('name', ""),
        'venue_name': venue.get('name') or "Venue TBA",
        'venue_city': venue.get('city', {}).get('name', ""),
        'venue_state': venue.get('state', {}).get('name', ""),
        'venue_address': venue.get('address', {}).get('line1', ""),
        'local_date': parse_date(start),
        'local_time': parse_time(start),
        'image_url': get_best_image(event.get('images')),
        'ticket_url': event.get('url') or venue.get('url') or "",
    }


def saved_events(request):
    context = {
        'events': SavedEvent.objects.all(),
    }
    return render(request, 'saved.html', context)


@require_POST
def save_event(request):
    form = SavedEventForm(request.POST)
    event_id = request.POST.get('event_id', '')

    if SavedEvent.objects.filter(event_id=event_id).exists():
        messages.info(request, "That event is already in your saved events.")
    elif form.is_valid():
        event = form.save()
        messages.success(request, f"Saved \"{event.name}\".")
    else:
        messages.error(request, "Sorry That event could not be saved.")

    return redirect_back(request, 'index')


def edit_event(request, pk):
    event = get_object_or_404(SavedEvent, pk=pk)

    if request.method == 'POST':
        form = SavedEventNotesForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated notes for \"{event.name}\".")
            return redirect('saved_events')
        messages.error(request, "Sorry Your notes could not be saved.")
    else:
        form = SavedEventNotesForm(instance=event)

    return render(request, 'edit_event.html', {'event': event, 'form': form})


@require_POST
def delete_event(request, pk):
    event = get_object_or_404(SavedEvent, pk=pk)
    event.delete()
    messages.success(request, f"Removed \"{event.name}\".")
    return redirect_back(request, 'saved_events')


def redirect_back(request, fallback):
    next_url = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)
