from rest_framework import serializers
from django.db import transaction

from bookings.models import Booking, Hotel, Room


class HotelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hotel
        fields = ["id", "name", "city", "address", "created_at"]
        read_only_fields = ["id", "created_at"]


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = [
            "id",
            "hotel",
            "number",
            "capacity",
            "price_per_night",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            "id",
            "room",
            "guest_name",
            "guest_email",
            "date_from",
            "date_to",
            "status",
            "total_price",
            "created_at",
        ]
        read_only_fields = ["id", "status", "total_price", "created_at"]

    def validate(self, attrs):
        date_from = attrs.get("date_from")
        date_to = attrs.get("date_to")

        if date_from and date_to and date_from >= date_to:
            raise serializers.ValidationError(
                {"date_to": "date_to must be later than date_from."}
            )

        return attrs

    def create(self, validated_data):
        room_id = validated_data.pop("room").id
        date_from = validated_data["date_from"]
        date_to = validated_data["date_to"]

        with transaction.atomic():
            room = Room.objects.select_for_update().get(pk=room_id)

            if not room.is_active:
                raise serializers.ValidationError(
                    {"room": "Cannot create booking for inactive room."}
                )

            has_overlap = Booking.objects.filter(
                room=room,
                status=Booking.Status.ACTIVE,
                date_from__lt=date_to,
                date_to__gt=date_from,
            ).exists()
            if has_overlap:
                raise serializers.ValidationError(
                    {"date_from": "Room already has an active booking for these dates."}
                )

            nights = (date_to - date_from).days
            total_price = nights * room.price_per_night

            return Booking.objects.create(
                room=room,
                total_price=total_price,
                **validated_data,
            )
