from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from bookings.models import Booking, Hotel, Room
from bookings.serializers import BookingSerializer, HotelSerializer, RoomSerializer


class HotelViewSet(viewsets.ModelViewSet):
    queryset = Hotel.objects.all()
    serializer_class = HotelSerializer


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.select_related("hotel")
    serializer_class = RoomSerializer


class HotelRoomListView(ListAPIView):
    serializer_class = RoomSerializer

    def get_queryset(self):
        hotel = get_object_or_404(Hotel, pk=self.kwargs["hotel_id"])
        return hotel.rooms.all()


class BookingViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Booking.objects.select_related("room", "room__hotel")
    serializer_class = BookingSerializer

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        booking = self.get_object()
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])

        serializer = self.get_serializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)
