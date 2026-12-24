from django.urls import path
from . import views
urlpatterns = [
 path("",views.index,name="index"), path("auth/register/",views.register,name="register"), path("auth/login/",views.login_view,name="login"), path("auth/logout/",views.logout_view,name="logout"),
 path("buses/search/",views.search,name="search"), path("bookings/<int:schedule_id>/",views.book,name="book"), path("bookings/success/<int:booking_id>/",views.success,name="success"), path("bookings/ticket/<int:booking_id>/",views.ticket,name="ticket"), path("bookings/my-bookings/",views.my_bookings,name="my_bookings"),
 path("admin/dashboard/",views.dashboard,name="dashboard"), path("admin/add-bus/",views.add_bus,name="add_bus"), path("ml/predict/",views.predict,name="predict")]
