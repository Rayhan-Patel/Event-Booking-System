# Event Ticket Booking System

A full-stack Event Ticket Booking System built using **Django REST Framework, React, and Vite**. The application allows users to browse upcoming events, book tickets, manage their bookings, and cancel bookings. Administrators can create, update, delete events, and add seats.

## Features

### User Features

- User registration and login.
- JWT-based authentication.
- Browse upcoming events.
- View event details.
- View event images, venue, date, category, ticket price, and available seats.
- Book multiple tickets for an event.
- View personal bookings.
- Cancel bookings before the event starts.
- Automatic restoration of available seats when a booking is cancelled.

### Admin Features

- Admin dashboard.
- View event statistics.
- Create new events.
- Update existing events.
- Upload and manage event images.
- Delete events.
- Add additional seats to existing events.
- Admin-only access to event management functionality.

### Business Rules

- Each event has a unique event code.
- Users cannot book past events.
- Ticket quantity must be a whole number of at least 1.
- Users cannot book more tickets than the available seats.
- Available seats decrease after a successful booking.
- Each booking stores the ticket quantity and total price.
- The booking price is calculated using the ticket price at the time of booking.
- Only the user who made a booking can cancel it.
- Bookings can only be cancelled before the event starts.
- A booking cannot be cancelled more than once.
- Cancelled bookings restore the corresponding number of available seats.
- Events with existing booking records cannot be deleted.

## Technology Stack

### Backend

- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT
- SQLite (development database)
- Pillow (image handling)

### Frontend

- React
- Vite
- HTML5
- CSS3
- JavaScript
- Axios
- React Router DOM

## Project Structure

```text
Event-Booking-System/
│
├── backend/
│   ├── accounts/
│   ├── events/
│   ├── bookings/
│   ├── common/
│   ├── manage.py
│   ├── requirements.txt
│   └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── prompts/
│   └── AI conversation exports
│
├── screenshots/
│   └── application screenshots
│
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Event-Booking-System
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

**macOS/Linux:**

```bash
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Create and configure your environment variables if your project uses a `.env` file.

Apply database migrations:

```bash
python manage.py migrate
```

Create an administrator account:

```bash
python manage.py createsuperuser
```

Start the Django development server:

```bash
python manage.py runserver
```

Backend server:

```text
http://127.0.0.1:8000/
```

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Frontend application:

```text
http://localhost:5173/
```

## API Endpoints

The backend exposes REST API endpoints for authentication, event management, and ticket bookings.

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Log in |
| POST | `/api/auth/refresh` | Refresh access token |
| POST | `/api/auth/logout` | Log out |

### Events

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/events/` | List upcoming events | Public/authenticated as configured |
| GET | `/api/events/<id>` | Retrieve event details | Authenticated |
| POST | `/api/events/` | Create an event | Admin |
| PATCH | `/api/events/<id>` | Update an event | Admin |
| DELETE | `/api/events/<id>` | Delete an event | Admin |
| POST | `/api/events/<id>/add-seats/` | Add seats to an event | Admin |
| POST | `/api/events/<id>/book` | Book event tickets | Authenticated |

### Bookings

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/bookings/me/` | View logged-in user's bookings |
| PATCH | `/api/bookings/<booking_id>/cancel/` | Cancel a booking |

**Note:** Protected endpoints require a valid JWT access token in the Authorization header.

```http
Authorization: Bearer <access_token>
```

## Booking Example

### Request

```http
POST /api/events/1/book
```

Request body:

```json
{
    "tickets": 2
}
```

When the booking is successful:

- A booking record is created.
- The total price is calculated.
- Available seats are reduced by the requested ticket quantity.
- The booking status is set to confirmed.

### Cancellation

A user can cancel their own booking before the event starts.

When cancellation succeeds:

- Booking status changes to cancelled.
- Available seats are restored.
- The same booking cannot be cancelled again.

## Screenshots

Add screenshots of your actual application in the `screenshots/` directory.

### Home Page

![Home Page](screenshots/home-page.png)

### Event Details

![Event Details](screenshots/event-details.png)

### User Bookings

![My Bookings](screenshots/my-bookings.png)

### Admin Dashboard

![Admin Dashboard](screenshots/admin-dashboard.png)

### Create Event

![Create Event](screenshots/create-event.png)

## Running Tests

### Backend Tests

Navigate to the backend directory and activate the virtual environment.

Run Django tests:

```bash
python manage.py test
```

### Frontend Build Test

Navigate to the frontend directory:

```bash
npm run build
```

### Test Report

Add your actual test results below after running the test suites.

| Test Suite | Command | Result |
|---|---|---|
| Backend | `python manage.py test` | Update with actual result |
| Frontend build | `npm run build` | Update with actual result |

For submission, include a test report showing the actual number of tests passed, failed, and skipped.

## Git and Version Control

Git was used to track project development through meaningful commits.

Example commit messages:

```bash
git add .
git commit -m "feat: implement user authentication"

git add .
git commit -m "feat: implement event management"

git add .
git commit -m "feat: implement ticket booking"

git add .
git commit -m "test: add booking business rule tests"
```

For commits involving AI assistance, include the required AI co-author trailer as specified in the assessment.

## My AI Usage

### AI Tools Used

- **ChatGPT (OpenAI)**

### How I Used AI

I used ChatGPT as an AI development assistant throughout the development of this project.

Some of the ways I used AI include:

- Discussing backend architecture and REST API design.
- Understanding Django REST Framework concepts.
- Getting assistance with serializers, views, services, models, and permissions.
- Debugging backend errors and API responses.
- Understanding JWT authentication and token refresh handling.
- Developing React components and frontend functionality.
- Improving CSS layouts and responsive design.
- Understanding booking cancellation and seat restoration business rules.
- Reviewing project requirements and identifying missing functionality.
- Preparing project documentation.

### My Reflection on AI Usage

AI assistance helped me understand unfamiliar concepts, troubleshoot errors more efficiently, and explore different implementation approaches.

However, I treated AI-generated suggestions as assistance rather than blindly accepting them. I reviewed the code, adapted solutions to my project structure, tested functionality, and made implementation decisions based on the project requirements.

Using AI improved my development workflow while helping me strengthen my understanding of full-stack application development.

### AI Conversation History

The original AI conversation exports used during this assessment are maintained in the `prompts/` directory.

These files are included to provide transparency about how AI tools were used throughout the development process.

## Future Improvements

- Payment gateway integration.
- Automated refund processing.
- Email notifications for successful bookings and cancellations.
- Admin booking management.
- Event reviews and ratings.
- Advanced event search and filtering.
- Deployment to a cloud hosting platform.

## Author

**Your Name**


---

This project was developed as part of the **TDD Kata: Event Ticket Booking System** assessment.