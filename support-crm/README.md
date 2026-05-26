# Support CRM System

A fully functional customer support ticketing system built with Python + FastAPI + SQLite.

## Tech Stack
- **Backend:** Python, FastAPI
- **Database:** SQLite
- **Frontend:** HTML, Tailwind CSS
- **Deployment:** Railway.app

## Setup Instructions

1. Clone the repository
2. Create a virtual environment:
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Mac/Linux

3. Install dependencies:
   pip install -r requirements.txt

4. Run the app:
   uvicorn main:app --reload

5. Open browser at:
   http://localhost:8000

## Features
- Create support tickets
- List all tickets
- Search by name, email, ID
- Filter by status
- View & update tickets
- Add notes/comments