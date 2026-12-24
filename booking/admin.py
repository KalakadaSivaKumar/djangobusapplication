from django.contrib import admin
from .models import Profile, Bus, Schedule, Booking, Passenger
admin.site.register([Profile, Bus, Schedule, Booking, Passenger])
