from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
from typing import List

app = FastAPI(title="Hotel Booking API")

bookings: List[dict] = []


class Customer(BaseModel):
    name: str
    phone: str
    email: str


class Room(BaseModel):
    room_number: int
    description: str


class Booking(BaseModel):
    customer: Customer
    room: Room
    reservation_date: date


class BookingResponse(BaseModel):
    id: int
    customer: Customer
    room: Room
    reservation_date: date


@app.get("/booking", response_model=List[BookingResponse])
def get_bookings():
    return bookings


@app.post("/booking", response_model=List[BookingResponse], status_code=200)
def create_booking(booking: Booking):
    # Validate room number is between 1 and 9
    if booking.room.room_number < 1 or booking.room.room_number > 9:
        raise HTTPException(
            status_code=422,
            detail="Room numbers are between 1 and 9 only."
        )

    # Check if room is already booked on that date
    for existing in bookings:
        if (
            existing["room"]["room_number"] == booking.room.room_number
            and existing["reservation_date"] == booking.reservation_date.isoformat()
        ):
            raise HTTPException(
                status_code=409,
                detail=f"Room {booking.room.room_number} is no longer available for {booking.reservation_date}."
            )

    new_booking = {
        "id": len(bookings) + 1,
        "customer": booking.customer.dict(),
        "room": booking.room.dict(),
        "reservation_date": booking.reservation_date.isoformat(),
    }
    bookings.append(new_booking)

    return bookings