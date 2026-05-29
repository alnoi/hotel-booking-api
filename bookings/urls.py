from django.urls import include, path
from rest_framework.routers import DefaultRouter

from bookings.views import BookingViewSet, HotelRoomListView, HotelViewSet, RoomViewSet


router = DefaultRouter()
router.register("api/hotels", HotelViewSet, basename="hotel")
router.register("api/rooms", RoomViewSet, basename="room")
router.register("api/bookings", BookingViewSet, basename="booking")

urlpatterns = [
    path("api/hotels/<int:hotel_id>/rooms/", HotelRoomListView.as_view()),
    path("", include(router.urls)),
]
