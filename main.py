from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

# ---------------- Q1 ----------------
@app.get("/")
def home():
    return {"message": "Welcome to CineStar Booking 🎬"}


# ---------------- DATA ----------------
movies = [
    {"id": 1, "title": "Pushpa 2", "genre": "Action", "language": "Telugu", "duration_mins": 180, "ticket_price": 250, "seats_available": 50},
    {"id": 2, "title": "3 Idiots", "genre": "Drama", "language": "Hindi", "duration_mins": 170, "ticket_price": 200, "seats_available": 40},
    {"id": 3, "title": "KGF", "genre": "Action", "language": "Kannada", "duration_mins": 160, "ticket_price": 220, "seats_available": 30},
    {"id": 4, "title": "Drishyam", "genre": "Thriller", "language": "Hindi", "duration_mins": 150, "ticket_price": 180, "seats_available": 25},
    {"id": 5, "title": "Jawan", "genre": "Action", "language": "Hindi", "duration_mins": 165, "ticket_price": 240, "seats_available": 35},
    {"id": 6, "title": "Stree", "genre": "Horror", "language": "Hindi", "duration_mins": 140, "ticket_price": 150, "seats_available": 20}
]

bookings = []
holds = []
booking_counter = 1


# ---------------- HELPERS (Q7) ----------------
def find_movie(movie_id: int):
    for m in movies:
        if m["id"] == movie_id:
            return m
    return None


def calculate_ticket_cost(base_price, seats, seat_type, promo_code):
    multiplier = 1

    if seat_type == "premium":
        multiplier = 1.5
    elif seat_type == "recliner":
        multiplier = 2

    original_cost = base_price * seats * multiplier

    discount = 0
    if promo_code == "SAVE10":
        discount = 0.1
    elif promo_code == "SAVE20":
        discount = 0.2

    final_cost = original_cost * (1 - discount)

    return int(original_cost), int(final_cost)


# ---------------- Q2 ----------------
@app.get("/movies")
def get_movies():
    return {
        "movies": movies,
        "total": len(movies),
        "total_seats_available": sum(m["seats_available"] for m in movies)
    }


# ---------------- Q5 ----------------
@app.get("/movies/summary")
def summary():
    return {
        "total_movies": len(movies),
        "most_expensive": max(movies, key=lambda x: x["ticket_price"]),
        "cheapest": min(movies, key=lambda x: x["ticket_price"]),
        "total_seats": sum(m["seats_available"] for m in movies),
        "genre_count": {
            "Action": len([m for m in movies if m["genre"] == "Action"]),
            "Drama": len([m for m in movies if m["genre"] == "Drama"]),
            "Horror": len([m for m in movies if m["genre"] == "Horror"]),
            "Thriller": len([m for m in movies if m["genre"] == "Thriller"]),
        }
    }
# ---------------- Q16 ----------------
@app.get("/movies/search")
def search_movies(keyword: str):
    result = [
        m for m in movies
        if keyword.lower() in m["title"].lower()
        or keyword.lower() in m["genre"].lower()
        or keyword.lower() in m["language"].lower()
    ]

    if not result:
        return {"message": "No movies found"}

    return {"total_found": len(result), "movies": result}




# ---------------- Q4 ----------------
@app.get("/bookings")
def get_bookings():
    return {
        "bookings": bookings,
        "total": len(bookings),
        "total_revenue": sum(b["final_cost"] for b in bookings)
    }


# ---------------- Q6 ----------------
class BookingRequest(BaseModel):
    customer_name: str = Field(..., min_length=2)
    movie_id: int = Field(..., gt=0)
    seats: int = Field(..., gt=0, le=10)
    phone: str = Field(..., min_length=10)
    seat_type: str = "standard"
    promo_code: str = ""


# ---------------- Q8 + Q9 ----------------
@app.post("/bookings", status_code=201)
def create_booking(data: BookingRequest):
    global booking_counter

    movie = find_movie(data.movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if movie["seats_available"] < data.seats:
        raise HTTPException(status_code=400, detail="Not enough seats")

    original, final = calculate_ticket_cost(
        movie["ticket_price"], data.seats, data.seat_type, data.promo_code
    )

    movie["seats_available"] -= data.seats

    booking = {
        "booking_id": booking_counter,
        "customer_name": data.customer_name,
        "movie": movie["title"],
        "seats": data.seats,
        "seat_type": data.seat_type,
        "original_cost": original,
        "final_cost": final
    }

    bookings.append(booking)
    booking_counter += 1

    return {"message": "Booking successful", "booking": booking}


# ---------------- Q10 ----------------
@app.get("/movies/filter")
def filter_movies(
    genre: Optional[str] = None,
    language: Optional[str] = None,
    max_price: Optional[int] = None,
    min_seats: Optional[int] = None
):
    result = movies

    if genre is not None:
        result = [m for m in result if m["genre"].lower() == genre.lower()]

    if language is not None:
        result = [m for m in result if m["language"].lower() == language.lower()]

    if max_price is not None:
        result = [m for m in result if m["ticket_price"] <= max_price]

    if min_seats is not None:
        result = [m for m in result if m["seats_available"] >= min_seats]

    return {"results": result}


# ---------------- Q11 ----------------
class NewMovie(BaseModel):
    title: str = Field(..., min_length=2)
    genre: str = Field(..., min_length=2)
    language: str = Field(..., min_length=2)
    duration_mins: int = Field(..., gt=0)
    ticket_price: int = Field(..., gt=0)
    seats_available: int = Field(..., gt=0)


@app.post("/movies", status_code=201)
def add_movie(movie: NewMovie):
    for m in movies:
        if m["title"].lower() == movie.title.lower():
            return {"error": "Movie already exists"}

    new_movie = movie.dict()
    new_movie["id"] = len(movies) + 1
    movies.append(new_movie)

    return {"message": "Movie added", "movie": new_movie}


# ---------------- Q12 ----------------
@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, ticket_price: Optional[int] = None, seats_available: Optional[int] = None):
    movie = find_movie(movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if ticket_price is not None:
        movie["ticket_price"] = ticket_price

    if seats_available is not None:
        movie["seats_available"] = seats_available

    return {"message": "Updated", "movie": movie}


# ---------------- Q13 ----------------
@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    movie = find_movie(movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    for b in bookings:
        if b["movie"] == movie["title"]:
            return {"error": "Cannot delete movie with bookings"}

    movies.remove(movie)
    return {"message": "Movie deleted"}


# ---------------- Q14 ----------------
@app.post("/seat-hold")
def hold_seats(customer_name: str, movie_id: int, seats: int):
    movie = find_movie(movie_id)

    if not movie:
        return {"error": "Movie not found"}

    if movie["seats_available"] < seats:
        return {"error": "Not enough seats"}

    movie["seats_available"] -= seats

    hold = {
        "hold_id": len(holds) + 1,
        "customer": customer_name,
        "movie_id": movie_id,
        "seats": seats
    }

    holds.append(hold)
    return {"message": "Seat held", "hold": hold}


@app.get("/seat-hold")
def get_holds():
    return holds


# ---------------- Q15 ----------------
@app.post("/seat-confirm/{hold_id}")
def confirm_hold(hold_id: int):
    for h in holds:
        if h["hold_id"] == hold_id:
            movie = find_movie(h["movie_id"])

            booking = {
                "booking_id": len(bookings) + 1,
                "customer_name": h["customer"],
                "movie": movie["title"],
                "seats": h["seats"],
                "final_cost": h["seats"] * movie["ticket_price"]
            }

            bookings.append(booking)
            holds.remove(h)

            return {"message": "Booking confirmed", "booking": booking}

    return {"error": "Hold not found"}


@app.delete("/seat-release/{hold_id}")
def release_hold(hold_id: int):
    for h in holds:
        if h["hold_id"] == hold_id:
            movie = find_movie(h["movie_id"])
            movie["seats_available"] += h["seats"]
            holds.remove(h)
            return {"message": "Hold released"}

    return {"error": "Hold not found"}



# ---------------- Q17 ----------------
@app.get("/movies/sort")
def sort_movies(sort_by: str = "ticket_price", order: str = "asc"):
    if sort_by not in ["ticket_price", "title", "duration_mins", "seats_available"]:
        return {"error": "Invalid sort_by"}

    reverse = True if order == "desc" else False

    return {"movies": sorted(movies, key=lambda x: x[sort_by], reverse=reverse)}


# ---------------- Q18 ----------------
@app.get("/movies/page")
def paginate_movies(page: int = 1, limit: int = 3):
    start = (page - 1) * limit
    end = start + limit

    return {
        "page": page,
        "total_pages": (len(movies) + limit - 1) // limit,
        "movies": movies[start:end]
    }


# ---------------- Q19 ----------------
@app.get("/bookings/search")
def search_bookings(name: str):
    result = [b for b in bookings if name.lower() in b["customer_name"].lower()]
    return {"results": result}


@app.get("/bookings/sort")
def sort_bookings():
    return {"bookings": sorted(bookings, key=lambda x: x["final_cost"])}


@app.get("/bookings/page")
def paginate_bookings(page: int = 1, limit: int = 2):
    start = (page - 1) * limit
    end = start + limit
    return {"bookings": bookings[start:end]}


# ---------------- Q20 ----------------
@app.get("/movies/browse")
def browse_movies(
    keyword: Optional[str] = None,
    genre: Optional[str] = None,
    language: Optional[str] = None,
    sort_by: str = "ticket_price",
    order: str = "asc",
    page: int = 1,
    limit: int = 3
):
    result = movies

    if keyword:
        result = [m for m in result if keyword.lower() in m["title"].lower()]

    if genre:
        result = [m for m in result if m["genre"].lower() == genre.lower()]

    if language:
        result = [m for m in result if m["language"].lower() == language.lower()]

    reverse = True if order == "desc" else False
    result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)

    start = (page - 1) * limit
    end = start + limit

    return {
        "total": len(result),
        "page": page,
        "movies": result[start:end]
    }


# ---------------- Q3 ----------------
@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    movie = find_movie(movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie