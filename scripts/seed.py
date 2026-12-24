import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE","smart_booking.settings")
import django
django.setup()
from datetime import date
from django.contrib.auth.models import User
from booking.models import Profile, Bus, Schedule
# Reset only demo data; do not run on a database you need to preserve.
Schedule.objects.all().delete(); Bus.objects.all().delete(); Profile.objects.all().delete(); User.objects.filter(username__in=["admin@busbooking.com","demo@busbooking.com"]).delete()
admin=User.objects.create_user(username="admin@busbooking.com",email="admin@busbooking.com",password="admin123",first_name="Admin",is_staff=True)
Profile.objects.create(user=admin,name="Admin",is_admin=True)
demo=User.objects.create_user(username="demo@busbooking.com",email="demo@busbooking.com",password="demo123",first_name="Demo User")
Profile.objects.create(user=demo,name="Demo User")
buses=[]
for number,name,typ,operator,rating in [("AP01AB1234","Sree Travels","AC Sleeper","Sree Travels",4.5),("AP02CD5678","Express Line","AC Seater","Express Line",4.2),("TS03EF9012","South India Travels","Volvo Multi-Axle","South India Travels",4.7),("AP04GH3456","City Connect","Non-AC Seater","City Connect",4.0),("AP05JK7890","Coastal Express","AC Sleeper","Coastal Express",4.4),("TS06LM1234","Deccan Travels","AC Seater","Deccan Travels",4.3)]: buses.append(Bus.objects.create(bus_number=number,name=name,bus_type=typ,operator=operator,total_seats=40,rating=rating))
routes=[("Visakhapatnam","Kadapa",799,"19:30","06:30"),("Visakhapatnam","Hyderabad",899,"20:00","07:00"),("Visakhapatnam","Vijayawada",549,"22:00","05:30"),("Visakhapatnam","Tirupati",899,"18:30","07:30"),("Visakhapatnam","Nellore",699,"21:00","05:00"),("Visakhapatnam","Bengaluru",1299,"18:30","09:00"),("Hyderabad","Kadapa",749,"21:00","05:30"),("Hyderabad","Visakhapatnam",949,"19:30","06:30"),("Kadapa","Visakhapatnam",799,"20:30","07:00"),("Kadapa","Hyderabad",749,"21:30","05:30"),("Tirupati","Visakhapatnam",899,"19:00","07:30"),("Vijayawada","Visakhapatnam",549,"21:00","04:30")]
dates=[date(2026,11,d) for d in range(1,12)]
for ri,(source,dest,price,dep,arr) in enumerate(routes):
 for di,dt in enumerate(dates): Schedule.objects.create(bus=buses[(ri+di)%len(buses)],source=source,destination=dest,travel_date=dt,departure=dep,arrival=arr,price=price+(di%3)*50)
print("Seeded 12 routes across 11 dates (132 schedules). Demo: demo@busbooking.com / demo123; admin: admin@busbooking.com / admin123")
