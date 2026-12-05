
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app import crud, schemas, models

app = FastAPI(
    title="Ticket Management API",
    description="A persistent and validated ticket management REST API",
    version="1.0.0"
)


# ---------------- USERS ----------------

@app.post("/users", response_model=schemas.UserResponse, status_code=201, tags=["Users"])
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_user(db, user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")


@app.get("/users", response_model=list[schemas.UserResponse], tags=["Users"])
def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return crud.get_users(db, skip, limit)


# ---------------- TICKETS ----------------

@app.post("/tickets", response_model=schemas.TicketResponse, status_code=201, tags=["Tickets"])
def create_ticket(ticket: schemas.TicketCreate, db: Session = Depends(get_db)):
    if db.get(models.User, ticket.user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    return crud.create_ticket(db, ticket)


@app.get("/tickets", response_model=list[schemas.TicketResponse], tags=["Tickets"])
def get_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: schemas.TicketStatus | None = None,
    priority: schemas.TicketPriority | None = None,
    db: Session = Depends(get_db)
):
    return crud.get_tickets(db, skip, limit, status, priority)


@app.get("/tickets/{ticket_id}", response_model=schemas.TicketResponse, tags=["Tickets"])
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = crud.get_ticket(db, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return ticket


@app.put("/tickets/{ticket_id}", response_model=schemas.TicketResponse, tags=["Tickets"])
def update_ticket(
    ticket_id: int,
    updates: schemas.TicketUpdate,
    db: Session = Depends(get_db)
):
    ticket = crud.get_ticket(db, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return crud.update_ticket(
        db,
        ticket,
        updates.model_dump(exclude_unset=True)
    )


@app.delete("/tickets/{ticket_id}", status_code=204, tags=["Tickets"])
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = crud.get_ticket(db, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    crud.delete_ticket(db, ticket)


# ---------------- COMMENTS ----------------

@app.post(
    "/tickets/{ticket_id}/comments",
    response_model=schemas.CommentResponse,
    status_code=201,
    tags=["Comments"]
)
def create_comment(
    ticket_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db)
):
    if crud.get_ticket(db, ticket_id) is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if db.get(models.User, comment.user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    return crud.create_comment(db, comment, ticket_id)


@app.get(
    "/tickets/{ticket_id}/comments",
    response_model=list[schemas.CommentResponse],
    tags=["Comments"]
)
def get_comments(ticket_id: int, db: Session = Depends(get_db)):
    if crud.get_ticket(db, ticket_id) is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return crud.get_comments(db, ticket_id)
