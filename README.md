# FoodLoop – An Intelligent Food Waste Redistribution Platform

FoodLoop is a web-based food redistribution platform that connects food donors, NGOs, and volunteers to reduce food waste and support people in need.

The platform allows donors to share surplus food, NGOs to request available donations, and volunteers to manage food pickups and deliveries. It also includes an AI-based demand prediction model to estimate food pickup requests.

## Features

### 1. User Authentication
- User registration and login.
- JWT-based authentication.
- Role-based access for donors, NGOs, volunteers, and administrators.
- Protected API endpoints.

### 2. Donor Module
- Create food donations.
- View available and previously created donations.
- Update and delete donations.
- Track donation status.
- Provide pickup addresses.

### 3. NGO Module
- Create and manage NGO profiles.
- View available food donations.
- Request food pickups.
- Track pickup requests.
- View completed pickups.

### 4. Volunteer Module
- Create and update volunteer profiles.
- Manage availability.
- View available pickup requests.
- Accept pickup assignments.
- Update pickup status.
- Track completed deliveries.

### 5. Smart Food Matching
- Matches food donations with eligible NGOs.
- Considers NGO service radius.
- Uses geographical coordinates to calculate distances.

### 6. Real-Time Notifications
- WebSocket-based notification functionality.
- Notifies relevant users about pickup-related updates.

### 7. Admin Module
- Approve or reject NGO registrations.
- View platform statistics.
- Access donation, pickup, and user analytics.

### 8. AI-Based Demand Prediction
- Uses a Gradient Boosting Regression model.
- Predicts expected food pickup requests.
- Considers city, food category, day, month, and historical demand features.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, HTML, CSS |
| Backend | Python, FastAPI |
| Database | MySQL |
| Authentication | JWT |
| ORM | SQLAlchemy |
| API Testing | Swagger UI, Postman |
| Real-Time Communication | WebSockets |
| Machine Learning | Scikit-learn, Pandas, NumPy |
| Model Serialization | Joblib |
| Geocoding | Geopy, OpenStreetMap |
| Frontend Development | Vite |

## AI-Based Demand Prediction

FoodLoop uses a Gradient Boosting Regression model to predict the expected number of food pickup requests.

### Features Used
- City
- Food category
- Day of the week
- Month
- Previous day's requests
- Previous 7-day average demand

### Machine Learning Libraries
- Python
- Pandas
- NumPy
- Scikit-learn
- Joblib

### Model Evaluation

The model was trained and evaluated using a synthetic demand dataset.

| Metric | Result |
|---|---:|
| MAE | 1.9160 |
| RMSE | 2.4724 |
| R² Score | 0.5777 |

**Note:** These evaluation metrics are based on synthetic data. Real-world performance validation is pending.

## Project Structure

FoodLoop/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── main.py
│   │   └── __init__.py
│   │
│   ├── requirements.txt
│   ├── create_admin.py
│   ├── create_tables.py
│   └── test_db.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── ml/
│   ├── data/
│   │   └── synthetic_demand.csv
│   ├── models/
│   │   └── demand_prediction_model.pkl
│   ├── notebooks/
│   └── src/
│       ├── explore_data.py
│       ├── generate_data.py
│       ├── predict.py
│       └── train_model.py
│
├── .gitignore
└── README.md
## Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.11 or later
- Node.js and npm
- MySQL 8.0 or later
- Git

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FoodLoop
```

### 2. Backend Setup

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r backend/requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration with your own database credentials and a securely generated secret key:

```env
DATABASE_URL=mysql+pymysql://YOUR_USERNAME:YOUR_PASSWORD@localhost:3306/foodloop_db
SECRET_KEY=YOUR_SECRET_KEY
```

Do not upload your `.env` file or expose your credentials.

### 4. Database Setup

Create the MySQL database:

```sql
CREATE DATABASE foodloop_db;
```

Ensure your MySQL server is running before starting the backend.

### 5. Start the Backend

From the project root:

```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8001
```

Backend URL:

`http://127.0.0.1:8001`

Swagger API documentation:

`http://127.0.0.1:8001/docs`

### 6. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the frontend:

`http://localhost:5173`

## API Documentation

FoodLoop provides REST APIs through FastAPI.

The API documentation is available through Swagger UI:

`http://127.0.0.1:8001/docs`

The backend includes API modules for:

- Authentication
- Donations
- NGOs
- Volunteers
- Pickups
- Smart matching
- Notifications
- Administration
- Demand prediction

## Future Improvements

- Validate demand prediction using real-world historical data.
- Improve model accuracy with additional demand-related features.
- Deploy the application to a cloud platform.
- Introduce automated testing and continuous integration.
- Improve production monitoring and scalability.

## Project Objective

FoodLoop aims to reduce food wastage by connecting food donors with organizations that can redistribute surplus food efficiently. By combining web technologies, geographical matching, real-time communication, and machine learning, the platform provides an integrated approach to food redistribution.

## Author

Developed as a full-stack and machine learning portfolio project.