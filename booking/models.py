from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import secrets, string
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="booking_profile")
    name = models.CharField(max_length=100)
    is_admin = models.BooleanField(default=False)
    def __str__(self): return self.user.email or self.user.username
class Bus(models.Model):
    bus_number=models.CharField(max_length=30,unique=True)
    name=models.CharField(max_length=100)
    bus_type=models.CharField(max_length=50)
    operator=models.CharField(max_length=100)
    total_seats=models.PositiveIntegerField(default=40)
    rating=models.FloatField(default=4.0)
    def __str__(self): return f"{self.name} ({self.bus_number})"
class Schedule(models.Model):
    bus=models.ForeignKey(Bus,on_delete=models.CASCADE,related_name="schedules")
    source=models.CharField(max_length=100)
    destination=models.CharField(max_length=100)
    travel_date=models.DateField()
    departure=models.CharField(max_length=10)
    arrival=models.CharField(max_length=10)
    price=models.FloatField()
    class Meta: ordering=["travel_date","price"]
    def __str__(self): return f"{self.source} to {self.destination} on {self.travel_date}"
class Booking(models.Model):
    booking_code=models.CharField(max_length=30,unique=True,default="",blank=True)
    user=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name="bus_bookings")
    schedule=models.ForeignKey(Schedule,on_delete=models.CASCADE,related_name="bookings")
    seats=models.CharField(max_length=200)
    amount=models.FloatField()
    status=models.CharField(max_length=30,default="CONFIRMED")
    booked_at=models.DateTimeField(default=timezone.now)
    def save(self,*args,**kwargs):
        if not self.booking_code: self.booking_code="BUS"+"".join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(8))
        super().save(*args,**kwargs)
    def __str__(self): return self.booking_code
class Passenger(models.Model):
    booking=models.ForeignKey(Booking,on_delete=models.CASCADE,related_name="passengers")
    name=models.CharField(max_length=100)
    age=models.PositiveIntegerField()
    gender=models.CharField(max_length=20)
    phone=models.CharField(max_length=20)
    def __str__(self): return self.name
