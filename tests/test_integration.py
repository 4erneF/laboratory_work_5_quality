"""Интеграционный тест сохранения брони в PostgreSQL."""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_persists_booking(db_session):
    room = Room(name="Тестовая комната", capacity=4)
    db_session.add(room)
    db_session.flush()

    room_id = room.id
    start = datetime(2030, 1, 15, 10)
    end = datetime(2030, 1, 15, 11)
    booking = book_room(
        room_id,
        "Анна",
        start,
        end,
        RoomRepository(db_session),
        BookingRepository(db_session),
    )
    booking_id = booking.id
    db_session.expire_all()

    stored = db_session.scalars(
        select(Booking).where(Booking.id == booking_id)
    ).one()

    assert stored.room_id == room_id
    assert stored.start_time == start
    assert stored.end_time == end
    assert stored.organizer == "Анна"
