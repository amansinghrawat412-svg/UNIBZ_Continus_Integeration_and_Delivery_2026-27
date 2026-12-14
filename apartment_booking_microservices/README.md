# Apartment Booking Microservices

This project separates the original Apartment Booking API into two FastAPI services.

## Services

- **Apartment Service** (`http://localhost:8001`): creates, lists, reads, updates and deactivates apartments.
- **Booking Service** (`http://localhost:8002`): creates, lists, updates and cancels bookings, and searches available apartments.

Each service owns a separate SQLite database. Booking Service checks apartment information by making an HTTP request to Apartment Service. It does not read Apartment Service's database directly.

## Run with Docker Compose

From this folder, run:

```bash
docker compose up --build
```

Open the API documentation:

- Apartment Service: http://localhost:8001/docs
- Booking Service: http://localhost:8002/docs

Stop the services with:

```bash
docker compose down
```

The named Docker volumes keep the two databases between container restarts. To delete the databases as well, use `docker compose down -v` (this permanently deletes the stored data).

## Important design note

Deleting an apartment is implemented as a soft delete: it sets `available` to `false` rather than physically deleting the row. This preserves the apartment ID referenced by historical bookings. The two services do not share a database or SQL foreign key.
