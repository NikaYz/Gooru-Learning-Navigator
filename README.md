# Gooru Navigator Backend

A robust Flask-based **Navigation Engine for personalized learning journeys**.  
This project models learning as a **dynamic system** rather than a static content store, tracking learner state evolution and providing data-driven recommendations and teacher insights.

---

## System Overview

The **Gooru Learning Navigator** acts as a GPS for education.

By modeling topics as nodes and prerequisites as edges, the backend functions as a navigation engine that powers the learning experience.

- **Location**: Current knowledge state (Proficiency)
- **Roads**: Learning paths defined by prerequisite relationships
- **Destination**: Learning goals and mastery

The system continuously updates based on learner activity and progress, exposing this evolving state through **visualization-friendly APIs**.

---

## Database Schema Explanation

The system uses a **relational MySQL schema (MySQL 8.0)** designed to enforce pedagogical integrity and support complex graph traversals.

### Core Entities

- **Users (`users`)**  
  Manages profiles with Role-Based Access Control (RBAC).  
  Roles include `learner` and `teacher`.  
  Passwords are secured using **Bcrypt hashing**.

- **Topics (`topics`)**  
  Units of learning (e.g., Linear Algebra, Probability).

- **Prerequisites (`prerequisites`)**  
  A self-referencing table on topics that defines a **Directed Acyclic Graph (DAG)**.  
  Includes validation to prevent circular dependencies (e.g., a topic cannot require itself).

- **Learner Proficiency (`learner_proficiency`)**  
  Tracks the mastery score *(0.0 – 1.0)* of a learner per topic.

- **Activities (`activities`)**  
  Logs student engagement across activity types:
  - reading
  - coding
  - discussion
  - quiz

---

## Design Assumptions

### Mastery Threshold
- A topic is considered **mastered** at a proficiency score of **0.7 (70%)**

### Recommendation Heuristic
- A topic is recommended if **all immediate prerequisites are mastered**
- If a topic has **no prerequisites** and has **not been started**, it is flagged as a **foundational topic**

### Access Control
- Learners can view **only their own** maps and activities
- Teachers have **global access** to learner data and specialized **Insights** endpoints

### Activity Diversity
- The system calculates a diversity score based on the **variety of activity types used**, encouraging balanced learning behavior

---

## API Documentation

### Authentication

| Endpoint | Method | Description |
|--------|--------|-------------|
| `/auth/register` | POST | Register a new user (Learner/Teacher) |
| `/auth/login` | POST | Authenticate user and return a JWT |

---

### Learner APIs

| Endpoint | Method | Description |
|--------|--------|-------------|
| `/api/learner/<id>/map` | GET | Get topics, edges, and current proficiency |
| `/api/learner/<id>/activities` | GET | Get aggregated activity counts |
| `/api/learner/<id>/recommendations` | GET | Get next topics based on graph logic |

---

### Teacher APIs

| Endpoint | Method | Description |
|--------|--------|-------------|
| `/api/teacher/learner/<id>/insights` | GET | Get risk level, weakest topic, and diversity score |

---

## Example Usage & Testing

### 1. User Registration & Login

**Register a new student**
```bash
curl -X POST http://127.0.0.1:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"student_03","password":"password123","role":"learner"}'
```
# Login as Student 01 (Pre-seeded)

```bash
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "student_01", "password": "password123"}'
```
### 2. Navigation Engine (Learner View)
Get Personalized Recommendations (Student 01)
Student 01 has mastered Linear Algebra (T1), so the engine suggests Probability (T2).

```bash
curl -X GET http://127.0.0.1:5000/api/learner/1/recommendations \
  -H "Authorization: Bearer <access_token>"
```
Response
```json
{
  "learner_id": 1,
  "recommendations": [
    {
      "reason": "You've cleared all prerequisites. Ready to advance!",
      "topic": "Probability"
    },
    {
      "reason": "This is a great foundational topic to start your journey.",
      "topic": "Python Basics"
    }
  ]
}
```
### 3. Teacher Insights (Teacher View)
Login as Teacher 01
```bash
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"teacher_01","password":"password123"}'
```
Get Insights for Student 01
```bash
curl -X GET http://127.0.0.1:5000/api/teacher/learner/1/insights \
  -H "Authorization: Bearer <teacher_token>"
```
Response
```json
{
  "activity_diversity": {
    "diversity_score": 1.0,
    "dominant_activity": "reading",
    "types_used": 4
  },
  "avg_proficiency": 0.62,
  "risk_level": "medium",
  "summary": "Learner shows medium risk and struggles most with Probability.",
  "weakest_topic": {
    "id": "T2",
    "name": "Probability",
    "score": 0.4
  }
}
```
### 4. Security Enforcement
Student 02 attempting to view Student 01's map
```bash
curl http://127.0.0.1:5000/api/learner/1/map \
  -H "Authorization: Bearer <student_02_token>"
```
Response
```json
{
  "error": "Access Denied: You can only view your own navigator map."
}
```
# Setup Instructions
 Environment Setup
```bash

# Clone the repository
git clone https://github.com/nikayz/gooru-learning-navigator.git
cd gooru_navigator

# Initialize Virtual Environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```
Start Database
```bash
docker-compose up -d
```
(MySQL runs on port 3307)

Install Dependencies
```bash
pip install -r requirements.txt
```
Seed Initial Data
```bash
python seed.py
```
Run Application
```bash
python run.py
```

# Folder Structure
```plaintext
gooru_navigator/
├── app/
│   ├── __init__.py    # App factory & extension init
│   ├── auth.py        # Authentication & Registration
│   ├── models.py      # SQLAlchemy Models & Graph Constraints
│   ├── routes.py      # Core API Endpoints (Learner/Teacher)
│   └── logic.py       # Recommendation Engine & Insights logic
├── seed.py            # Initial Data Seeding
├── run.py             # Server Entry Point
├── docker-compose.yml # MySQL Container Config
└── requirements.txt   # Dependencies
