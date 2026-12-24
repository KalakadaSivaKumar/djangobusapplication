# Generated manually for the initial Django conversion.
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Bus", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("bus_number", models.CharField(max_length=30, unique=True)), ("name", models.CharField(max_length=100)), ("bus_type", models.CharField(max_length=50)), ("operator", models.CharField(max_length=100)), ("total_seats", models.PositiveIntegerField(default=40)), ("rating", models.FloatField(default=4.0))]),
        migrations.CreateModel(name="Profile", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=100)), ("is_admin", models.BooleanField(default=False)), ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="booking_profile", to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="Schedule", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("source", models.CharField(max_length=100)), ("destination", models.CharField(max_length=100)), ("travel_date", models.DateField()), ("departure", models.CharField(max_length=10)), ("arrival", models.CharField(max_length=10)), ("price", models.FloatField()), ("bus", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="schedules", to="booking.bus"))], options={"ordering": ["travel_date", "price"]}),
        migrations.CreateModel(name="Booking", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("booking_code", models.CharField(blank=True, default="", max_length=30, unique=True)), ("seats", models.CharField(max_length=200)), ("amount", models.FloatField()), ("status", models.CharField(default="CONFIRMED", max_length=30)), ("booked_at", models.DateTimeField(default=django.utils.timezone.now)), ("schedule", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="bookings", to="booking.schedule")), ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="bus_bookings", to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="Passenger", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=100)), ("age", models.PositiveIntegerField()), ("gender", models.CharField(max_length=20)), ("phone", models.CharField(max_length=20)), ("booking", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="passengers", to="booking.booking"))]),
    ]
