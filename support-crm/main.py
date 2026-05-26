from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import get_db, init_db
from models import CreateTicket, UpdateTicket
from datetime import datetime
import random
import string

app = FastAPI()

# Initialize database on startup
@app.on_event("startup")
def startup():
    init_db()

# Generate unique ticket ID like TKT-001
def generate_ticket_id():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tickets")
    count = cursor.fetchone()[0]
    conn.close()
    return f"TKT-{str(count + 1).zfill(3)}"

# ─── API ROUTES ───────────────────────────────────────────

# 1. CREATE a ticket
@app.post("/api/tickets")
def create_ticket(ticket: CreateTicket):
    conn = get_db()
    cursor = conn.cursor()
    ticket_id = generate_ticket_id()
    cursor.execute("""
        INSERT INTO tickets (ticket_id, customer_name, customer_email, subject, description)
        VALUES (?, ?, ?, ?, ?)
    """, (ticket_id, ticket.customer_name, ticket.customer_email,
          ticket.subject, ticket.description))
    conn.commit()
    conn.close()
    return {"ticket_id": ticket_id, "created_at": datetime.now()}

# 2. GET all tickets (with optional search & filter)
@app.get("/api/tickets")
def get_tickets(status: str = None, search: str = None):
    conn = get_db()
    cursor = conn.cursor()
    query = "SELECT * FROM tickets WHERE 1=1"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if search:
        query += """ AND (customer_name LIKE ? OR customer_email LIKE ?
                    OR subject LIKE ? OR ticket_id LIKE ?)"""
        params.extend([f"%{search}%"] * 4)
    query += " ORDER BY created_at DESC"
    cursor.execute(query, params)
    tickets = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return tickets

# 3. GET single ticket by ID
@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
    ticket = cursor.fetchone()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    ticket = dict(ticket)
    cursor.execute("SELECT * FROM notes WHERE ticket_id = ?", (ticket_id,))
    ticket["notes"] = [dict(n) for n in cursor.fetchall()]
    conn.close()
    return ticket

# 4. UPDATE ticket status and/or add note
@app.put("/api/tickets/{ticket_id}")
def update_ticket(ticket_id: str, update: UpdateTicket):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Ticket not found")
    if update.status:
        cursor.execute("""
            UPDATE tickets SET status = ?, updated_at = ?
            WHERE ticket_id = ?
        """, (update.status, datetime.now(), ticket_id))
    if update.note:
        cursor.execute("""
            INSERT INTO notes (ticket_id, note_text) VALUES (?, ?)
        """, (ticket_id, update.note))
    conn.commit()
    conn.close()
    return {"success": True, "updated_at": datetime.now()}

# ─── SERVE FRONTEND ───────────────────────────────────────
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/create")
def create_page():
    return FileResponse("static/create.html")

@app.get("/ticket/{ticket_id}")
def ticket_page(ticket_id: str):
    return FileResponse("static/ticket.html")