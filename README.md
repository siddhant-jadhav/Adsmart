# AdSmart — Personalized Advertisement Delivery Platform

A full-stack personalized ad delivery system built with Python, FastAPI, and Streamlit. It uses machine learning (TF-IDF + Cosine Similarity) to match users with the most relevant advertisements based on their interests, browsing behavior, and demographics.

---

## Project Overview

AdSmart demonstrates the core architecture of a real-world ad-tech platform like Google Ads or Meta Ads. The system covers the complete ad lifecycle:

- **User Management** — Registration, authentication (JWT), and profile management with demographics and interests
- **Ad & Campaign Management** — Create, update, and manage advertisements and campaigns with budgets
- **Personalized Recommendations** — ML-powered ad matching using TF-IDF vectorization and cosine similarity
- **Analytics & Reporting** — Track impressions, clicks, and CTR with a real-time dashboard
- **Fraud Detection** — Detect click-bombing and abnormal click patterns
- **User Segmentation** — K-Means clustering to group users into targetable audience segments
- **Role-Based Access Control** — Admin, Advertiser, and User roles with granular permissions

---

## Setup Instructions

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git

### Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd adsmart
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate        # macOS / Linux
   # venv\Scripts\activate          # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment** (optional — defaults work out of the box)
   ```bash
   cp .env.example .env
   ```

5. **Seed the database with sample data**
   ```bash
   python data/seed_data.py
   ```
   This creates 20 users, 15 ads, 5 campaigns, 200 impressions, and 60 clicks.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| fastapi | REST API framework with automatic Swagger docs |
| uvicorn | ASGI server to run the FastAPI app |
| sqlalchemy | ORM for database operations (SQLite / PostgreSQL) |
| scikit-learn | TF-IDF vectorization, cosine similarity, K-Means clustering |
| numpy | Numerical operations for the ML pipeline |
| pandas | Data aggregation for analytics reports |
| streamlit | Interactive analytics dashboard |
| plotly | Charts and visualizations in the dashboard |
| python-jose | JWT token creation and verification |
| passlib + bcrypt | Secure password hashing |
| python-dotenv | Load environment variables from .env file |
| httpx / requests | HTTP client for service communication |
| pytest | Automated testing framework |

All dependencies are listed in `requirements.txt`.

---

## Execution Steps

### 1. Start the API Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- Swagger UI (interactive docs): http://localhost:8000/docs
- ReDoc (alternative docs): http://localhost:8000/redoc

### 2. Start the Analytics Dashboard

In a separate terminal:

```bash
streamlit run dashboard/streamlit_app.py
```

The dashboard opens at: http://localhost:8501

### 3. Run Tests

```bash
pytest tests/ -v
```

All 31 tests should pass across four modules (users, ads, recommendations, analytics).

### Default Login Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@adsmart.dev | admin123 |
| User | alice@example.com | password123 |
| Advertiser | david@example.com | password123 |

---

## Additional Project Details

### Project Structure

```
adsmart/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Environment settings
│   ├── database.py                # DB engine and session
│   ├── auth/                      # JWT handler, RBAC dependencies
│   ├── models/                    # SQLAlchemy ORM models
│   ├── schemas/                   # Pydantic request/response schemas
│   ├── services/                  # Business logic and recommendation engine
│   ├── routers/                   # API route handlers
│   ├── middleware/                # Request logging middleware
│   └── utils/                     # Fraud detection, user segmentation
├── dashboard/
│   └── streamlit_app.py           # Analytics dashboard
├── data/
│   └── seed_data.py               # Sample data generator
├── docs/
│   ├── screenshots/               # Dashboard and API screenshots
│   ├── architecture.md            # Architecture diagrams
│   └── system_design.md           # System design documentation
├── tests/                         # Automated test suite
├── documentation.md               # Full project documentation
├── requirements.txt               # Python dependencies
└── .env.example                   # Environment variable template
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/auth/register | Register a new user |
| POST | /api/v1/auth/login | Login and get JWT token |
| GET | /api/v1/users/ | List all users (Admin) |
| GET | /api/v1/users/{id} | Get user by ID |
| POST | /api/v1/ads/ | Create an advertisement |
| GET | /api/v1/ads/ | List all ads |
| POST | /api/v1/campaigns/ | Create a campaign |
| GET | /api/v1/campaigns/ | List all campaigns |
| GET | /api/v1/recommend/{user_id} | Get personalized ad recommendation |
| POST | /api/v1/analytics/impression | Record an impression |
| POST | /api/v1/analytics/click | Record a click |
| GET | /api/v1/analytics/report | Full analytics report (Admin) |
| POST | /api/v1/analytics/fraud-check | Run fraud detection (Admin) |
| GET | /health | Health check |

### Recommendation Algorithm

The engine uses a weighted scoring formula:

```
Score = 0.5 × Interest Match + 0.3 × CTR Score + 0.2 × Popularity Score
```

- **Interest Match** — TF-IDF + Cosine Similarity between user interests and ad keywords
- **CTR Score** — Historical clicks / impressions for the ad
- **Popularity Score** — Ad impression volume relative to the most-viewed ad

### Full Documentation

See `documentation.md` for the complete project write-up including problem statement, architecture details, database design, all six descriptive question answers, and screenshots.
# Adsmart
