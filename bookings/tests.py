from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APITestCase

from bookings.models import Booking, Hotel, Room


class HotelBookingApiTests(APITestCase):
    def create_hotel(self):
        return Hotel.objects.create(
            name="Central Hotel",
            city="Moscow",
            address="Tverskaya 1",
        )

    def create_room(self):
        return Room.objects.create(
            hotel=self.create_hotel(),
            number="101",
            capacity=2,
            price_per_night="150.00",
        )

    def create_booking_payload(self, room_id):
        return {
            "room": room_id,
            "guest_name": "Ivan Petrov",
            "guest_email": "ivan@example.com",
            "date_from": "2026-06-01",
            "date_to": "2026-06-03",
        }

    def test_create_hotel(self):
        response = self.client.post(
            reverse("hotel-list"),
            {
                "name": "Central Hotel",
                "city": "Moscow",
                "address": "Tverskaya 1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Hotel.objects.count(), 1)
        self.assertEqual(response.data["name"], "Central Hotel")

    def test_create_room(self):
        hotel = self.create_hotel()

        response = self.client.post(
            reverse("room-list"),
            {
                "hotel": hotel.id,
                "number": "101",
                "capacity": 2,
                "price_per_night": "150.00",
                "is_active": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Room.objects.count(), 1)
        self.assertEqual(response.data["number"], "101")

    def test_create_booking_successfully(self):
        room = self.create_room()

        response = self.client.post(
            reverse("booking-list"),
            self.create_booking_payload(room.id),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(response.data["status"], Booking.Status.ACTIVE)
        self.assertEqual(response.data["total_price"], "300.00")

    def test_create_booking_with_overlapping_dates_returns_error(self):
        room = self.create_room()
        Booking.objects.create(
            room=room,
            guest_name="Ivan Petrov",
            guest_email="ivan@example.com",
            date_from="2026-06-01",
            date_to="2026-06-03",
            total_price="300.00",
        )

        response = self.client.post(
            reverse("booking-list"),
            {
                "room": room.id,
                "guest_name": "Petr Ivanov",
                "guest_email": "petr@example.com",
                "date_from": "2026-06-02",
                "date_to": "2026-06-04",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Booking.objects.count(), 1)

    def test_cancel_booking(self):
        room = self.create_room()
        booking = Booking.objects.create(
            room=room,
            guest_name="Ivan Petrov",
            guest_email="ivan@example.com",
            date_from="2026-06-01",
            date_to="2026-06-03",
            total_price="300.00",
        )

        response = self.client.post(reverse("booking-cancel", args=[booking.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertEqual(response.data["status"], Booking.Status.CANCELLED)
