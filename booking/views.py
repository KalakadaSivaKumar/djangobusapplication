import io, json
from datetime import date
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from django.http import HttpResponse, JsonResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.dateparse import parse_date
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from .models import Profile, Bus, Schedule, Booking, Passenger
CITIES=["Visakhapatnam","Hyderabad","Kadapa","Vijayawada","Tirupati","Nellore","Bengaluru"]
def index(request): return render(request,"booking/index.html")
def register(request):
 if request.method=="POST":
  name=request.POST.get("name","").strip(); email=request.POST.get("email","").strip().lower(); password=request.POST.get("password","")
  if not name or not email or len(password)<6: messages.error(request,"Enter a name, valid email and password with at least 6 characters.")
  elif User.objects.filter(username=email).exists() or User.objects.filter(email=email).exists(): messages.error(request,"Email already registered.")
  else:
   u=User.objects.create_user(username=email,email=email,password=password,first_name=name[:150]); Profile.objects.create(user=u,name=name); messages.success(request,"Registration successful. Please log in."); return redirect("login")
 return render(request,"booking/register.html")
def login_view(request):
 if request.method=="POST":
  email=request.POST.get("email","").strip().lower(); password=request.POST.get("password",""); u=authenticate(request,username=email,password=password)
  if u:
   login(request,u); return redirect("search")
  messages.error(request,"Invalid email or password.")
 return render(request,"booking/login.html")
@login_required
def logout_view(request): logout(request); return redirect("index")
def is_admin(user): return user.is_authenticated and (user.is_staff or (hasattr(user,"booking_profile") and user.booking_profile.is_admin))
def search(request):
 source=request.GET.get("source","").strip(); destination=request.GET.get("destination","").strip(); travel_date=request.GET.get("travel_date","").strip()
 schedules=Schedule.objects.select_related("bus").all()
 if source: schedules=schedules.filter(source__iexact=source)
 if destination: schedules=schedules.filter(destination__iexact=destination)
 if travel_date:
  parsed=parse_date(travel_date)
  if parsed: schedules=schedules.filter(travel_date=parsed)
 return render(request,"booking/search.html",dict(schedules=schedules,source=source,destination=destination,travel_date=travel_date,cities=CITIES))
def occupied(schedule_id):
 result=set()
 for b in Booking.objects.filter(schedule_id=schedule_id,status="CONFIRMED").only("seats"):
  result.update(x.strip() for x in b.seats.split(",") if x.strip())
 return result
def book(request,schedule_id):
 schedule=get_object_or_404(Schedule.objects.select_related("bus"),pk=schedule_id); occ=occupied(schedule_id)
 if request.method=="POST":
  seats=list(dict.fromkeys(x.upper().strip() for x in request.POST.getlist("seats") if x.strip()))
  if not seats: messages.error(request,"Select at least one seat."); return redirect("book",schedule_id=schedule_id)
  allowed={f"{r}{c}" for r in range(1,(schedule.bus.total_seats+3)//4+1) for c in "ABCD"}
  if any(s not in allowed for s in seats): messages.error(request,"Invalid seat selected."); return redirect("book",schedule_id=schedule_id)
  if any(s in occ for s in seats): messages.error(request,"A selected seat is already booked. Please select again."); return redirect("book",schedule_id=schedule_id)
  names=request.POST.getlist("passenger_name"); ages=request.POST.getlist("passenger_age"); genders=request.POST.getlist("passenger_gender"); phones=request.POST.getlist("passenger_phone")
  if not all(len(x)==len(seats) for x in [names,ages,genders,phones]): messages.error(request,"Enter passenger details for every selected seat."); return redirect("book",schedule_id=schedule_id)
  try:
   with transaction.atomic():
    # Recheck seats inside the transaction to reduce double booking risk.
    occ_now=occupied(schedule_id)
    if any(s in occ_now for s in seats): raise ValueError("A selected seat was just booked. Please choose another seat.")
    b=Booking.objects.create(user=request.user if request.user.is_authenticated else None,schedule=schedule,seats=",".join(seats),amount=schedule.price*len(seats))
    for i in range(len(seats)):
     age=int(ages[i]); name=names[i].strip(); phone=phones[i].strip(); gender=genders[i]
     if not name or not phone or age<1 or age>120 or gender not in ["Male","Female","Other"]: raise ValueError("Please enter valid passenger details.")
     Passenger.objects.create(booking=b,name=name,age=age,gender=gender,phone=phone)
   return redirect("success",booking_id=b.id)
  except (ValueError,TypeError) as e: messages.error(request,str(e)); return redirect("book",schedule_id=schedule_id)
  except Exception: messages.error(request,"Booking could not be completed. Please try again."); return redirect("book",schedule_id=schedule_id)
 seats=[f"{r}{c}" for r in range(1,(schedule.bus.total_seats+3)//4+1) for c in "ABCD"][:schedule.bus.total_seats]
 return render(request,"booking/book.html",dict(schedule=schedule,seats=seats,occupied=occ))
def success(request,booking_id): return render(request,"booking/success.html",{"booking":get_object_or_404(Booking.objects.select_related("schedule__bus").prefetch_related("passengers"),pk=booking_id)})
def ticket(request,booking_id):
 b=get_object_or_404(Booking.objects.select_related("schedule__bus").prefetch_related("passengers"),pk=booking_id)
 if b.user_id and (not request.user.is_authenticated or (b.user_id!=request.user.id and not is_admin(request.user))): raise Http404
 buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=36,leftMargin=36,topMargin=36,bottomMargin=36); styles=getSampleStyleSheet()
 elems=[Paragraph("BUSBOOK AI - CONFIRMED BUS TICKET",styles["Title"]),Spacer(1,16)]
 s=b.schedule; rows=[["Booking ID",b.booking_code],["Bus",s.bus.name],["Bus Number",s.bus.bus_number],["Route",f"{s.source} -> {s.destination}"],["Travel Date",str(s.travel_date)],["Departure",s.departure],["Arrival",s.arrival],["Seats",b.seats],["Amount",f"Rs. {b.amount:.2f}"],["Status",b.status]]
 elems.append(Table(rows,colWidths=[120,360],style=[("GRID",(0,0),(-1,-1),.5,colors.grey),("BACKGROUND",(0,0),(0,-1),colors.lightgrey),("PADDING",(0,0),(-1,-1),8)])); elems += [Spacer(1,18),Paragraph("Passenger Details",styles["Heading2"])]
 pdata=[["Name","Age","Gender","Phone"]]+[[p.name,str(p.age),p.gender,p.phone] for p in b.passengers.all()]; elems.append(Table(pdata,colWidths=[150,50,80,200],style=[("GRID",(0,0),(-1,-1),.5,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.lightgrey),("PADDING",(0,0),(-1,-1),7)])); doc.build(elems)
 response=HttpResponse(buf.getvalue(),content_type="application/pdf"); response["Content-Disposition"]=f'attachment; filename="{b.booking_code}.pdf"'; return response
@login_required
def my_bookings(request): return render(request,"booking/my_bookings.html",{"bookings":Booking.objects.filter(user=request.user).select_related("schedule__bus").order_by("-booked_at")})
@login_required
def dashboard(request):
 if not is_admin(request.user): messages.error(request,"Admin access required."); return redirect("index")
 bookings=Booking.objects.select_related("schedule__bus").order_by("-booked_at")[:10]
 stats={"users":User.objects.count(),"buses":Bus.objects.count(),"schedules":Schedule.objects.count(),"bookings":Booking.objects.count(),"revenue":Booking.objects.filter(status="CONFIRMED").aggregate(v=Sum("amount"))["v"] or 0}
 return render(request,"booking/admin.html",dict(stats=stats,bookings=bookings,stat_items=[("Users",stats["users"],False),("Buses",stats["buses"],False),("Schedules",stats["schedules"],False),("Bookings",stats["bookings"],False),("Revenue",stats["revenue"],True)]))
@login_required
def add_bus(request):
 if not is_admin(request.user): messages.error(request,"Admin access required."); return redirect("index")
 if request.method=="POST":
  try:
   fields={k:request.POST.get(k,"").strip() for k in ["bus_number","bus_name","bus_type","operator","source","destination","travel_date","departure","arrival"]}; price=float(request.POST.get("price",0)); total_seats=int(request.POST.get("total_seats",40)); rating=float(request.POST.get("rating",4.0)); travel=parse_date(fields["travel_date"])
   if not all(fields.values()) or not travel: raise ValueError("Please fill in all required fields.")
   if fields["source"].lower()==fields["destination"].lower(): raise ValueError("From and To locations must be different.")
   if price<=0 or not 4<=total_seats<=100 or not 1<=rating<=5: raise ValueError("Enter a positive price, 4–100 seats and a rating between 1 and 5.")
   if Bus.objects.filter(bus_number=fields["bus_number"].upper()).exists(): raise ValueError("That bus number already exists.")
   with transaction.atomic():
    bus=Bus.objects.create(bus_number=fields["bus_number"].upper(),name=fields["bus_name"],bus_type=fields["bus_type"],operator=fields["operator"],total_seats=total_seats,rating=rating)
    Schedule.objects.create(bus=bus,source=fields["source"],destination=fields["destination"],travel_date=travel,departure=fields["departure"],arrival=fields["arrival"],price=price)
   messages.success(request,"Bus and schedule added successfully."); return redirect("dashboard")
  except ValueError as e: messages.error(request,str(e))
 return render(request,"booking/add_bus.html")
def predict(request):
 try:
  from .ml.predictor import predict_demand
  a=request.GET; result=predict_demand(int(a.get("month",9)),int(a.get("weekday",5)),int(a.get("departure_hour",20)),float(a.get("price",899)),float(a.get("rating",4.5)),int(a.get("days_before",3)))
  return JsonResponse(result)
 except (ValueError,ImportError) as e: return JsonResponse({"error":str(e)},status=400)
