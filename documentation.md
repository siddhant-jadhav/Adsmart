# AdSmart — Personalized Advertisement Delivery Platform

**Course:** System Design — Semester IV
**Institution:** ITM Skills University
**Program:** B.Tech CSE 2024–28

---

## Table of Contents

1. Problem Statement
2. Proposed Solution
3. System Architecture
4. Module Description
5. Database Design
6. Technology Stack
7. Implementation Details with Screenshots
8. Future Scope
9. Descriptive Questions

---

## 1. Problem Statement

Every time we open a website or scroll through a mobile app, we see advertisements. But not all ads are the same for every user — platforms like Google Ads and Meta Ads show different ads to different people based on their interests, age, location, and browsing behaviour. This is called personalized advertising.

Building such a system is not simple. The core challenge is: given a user visiting a webpage, how do we pick the right ad to show them in real time? The system needs to understand who the user is, what they care about, and which ad from a pool of thousands is the best match — all within a fraction of a second.

Beyond matching, there are several other problems:

- **User profiling** — How do we collect and organize user data (demographics, interests) in a way that is useful for matching?
- **Ad ranking** — When there are multiple ads that could fit, how do we decide which one to show first?
- **Click fraud** — Some users or bots click ads repeatedly to drain an advertiser's budget. How do we detect and prevent this?
- **Performance tracking** — Advertisers need to know how their ads are performing. How do we track impressions (views) and clicks accurately?
- **Scalability** — Real-world ad platforms handle millions of requests per second. The system design must account for this.

Our project, AdSmart, is an academic implementation that addresses all of these challenges at a smaller scale while demonstrating the same architectural principles used by production ad platforms.

---

## 2. Proposed Solution

AdSmart is a full-stack personalized ad delivery platform. It covers the complete lifecycle — from creating user accounts and uploading advertisements to delivering the most relevant ad to each user and tracking what happens after.

The heart of the system is a recommendation engine that uses machine learning to match users with ads. When a user asks for an ad, the engine scores every available ad against that user's profile using three factors:

- **Interest similarity (50% weight):** We compare the user's stated interests (like "technology, programming, AI") with each ad's target keywords using a technique called TF-IDF combined with cosine similarity. This tells us how closely the user's interests align with what the ad is about.

- **Click-through rate (30% weight):** We look at the ad's historical performance — how often people actually click on it after seeing it. An ad that gets clicked more often is likely more engaging, so it gets a higher score.

- **Popularity (20% weight):** We consider how many times the ad has been shown overall. This gives a small boost to ads that have broad appeal.

These three scores are combined into a single number. The ad with the highest combined score is the one we show to the user. This approach balances relevance (showing what the user cares about) with performance (showing what actually works).

The platform also includes fraud detection that catches users who click the same ad too many times too quickly, user segmentation that groups similar users together for batch targeting, and a visual analytics dashboard where advertisers can track their campaign performance.

---

## 3. System Architecture

The application follows a layered architecture, which means it is organized into distinct horizontal layers where each layer has a specific responsibility and only communicates with the layer directly below it.

**Client Layer** — This is what the end user interacts with. It can be a web browser hitting the API documentation page, a mobile application making REST calls, or the Streamlit analytics dashboard. None of these clients contain business logic; they simply send requests and display responses.

**API Layer (FastAPI)** — This is the gateway to the application. Every request passes through here. It handles routing (sending requests to the right handler), authentication (checking if the user is who they claim to be), and middleware (logging every request and enabling cross-origin access). The API is organized into separate routers for each domain: authentication, users, advertisements, campaigns, recommendations, and analytics.

**Service Layer** — This is where the actual business logic lives. When the API layer receives a request to recommend an ad, it delegates to the recommendation engine service. When someone clicks an ad, the analytics service records it and the fraud detector checks it. Each service is a self-contained module that can be tested and modified independently.

**Data Layer** — At the bottom is the database. We use SQLAlchemy as an ORM (Object Relational Mapper), which means we interact with the database using Python objects instead of writing raw SQL. The default database is SQLite for simplicity, but the ORM abstraction means we could switch to PostgreSQL or MongoDB without changing the service code.

The Streamlit dashboard takes a shortcut — instead of calling the API, it reads directly from the SQLite database for speed. In a production system, it would go through the API like everything else.

---

## 4. Module Description

### Authentication

Users register with an email and password. The password is hashed using bcrypt before storage — we never store plain text passwords. On login, the system validates credentials and returns a JWT (JSON Web Token), which is a signed token the client sends with every subsequent request. The server verifies this token to identify the user without needing to maintain server-side sessions.

We also implement role-based access control with three roles: admin (full platform access), advertiser (can create and manage ads), and user (can browse and receive recommendations). Each API endpoint checks the caller's role before allowing access.

### User Management

This module handles creating, reading, updating, and deleting user profiles. Each user has demographic information (age, gender, location) and a list of interests stored as comma-separated text. These interests are the primary input for the recommendation engine — they determine which ads are considered relevant for each user.

### Advertisement and Campaign Management

Advertisers create ads with a title, description, category (like technology, fashion, or sports), target keywords, budget, and cost-per-click. These target keywords are what the recommendation engine matches against user interests.

Campaigns group ads together under an advertiser with a total budget, start date, and end date. This allows advertisers to manage spending and scheduling at a higher level.

### Recommendation Engine

This is the most important module. It uses scikit-learn's TF-IDF vectorizer to convert text (user interests and ad keywords) into numerical vectors, then computes cosine similarity to measure how closely they match. It combines this with historical CTR data and impression counts to produce a final score. The ad with the highest score is returned as the recommendation.

The engine also supports batch recommendations — given a user segment (like "tech enthusiasts"), it can generate recommendations for all users in that group at once.

### Analytics

Every time an ad is shown to a user, we record an impression. Every time a user clicks an ad, we record a click. From these two event types, we calculate metrics like click-through rate (CTR = clicks / impressions), identify top-performing ads, and generate comprehensive reports.

### Fraud Detection

Before recording any click, we run it through the fraud detector. It checks two things: has this user clicked the same ad more than 5 times in the last 60 seconds (rapid clicking), and has this user clicked more than 20 ads total in the last 5 minutes (abnormal frequency). If either condition is met, the click is flagged as fraudulent and rejected.

### User Segmentation

This module uses K-Means clustering to group users based on their age and interests. It builds a feature matrix using normalized age values and TF-IDF encoded interest text, then runs K-Means to assign each user to a segment like "tech enthusiasts" or "sports fans." These segments enable advertisers to target groups of similar users instead of individuals.

### Analytics Dashboard

A four-page Streamlit web application that visualizes platform data in real time. It shows key performance indicators (total users, ads, impressions, clicks, CTR), charts for trends over time, category breakdowns, top-performing ads, user demographics, and recent click activity.

---

## 5. Database Design

The database uses five tables in a relational schema. Here is what each table stores and how they relate to each other.

### Users Table

Stores every registered user on the platform. Fields include a unique ID, name, email (unique), hashed password, age, gender, location, interests (as comma-separated text), role (admin/advertiser/user), active status, and timestamps for creation and last update. The email field is indexed for fast login lookups.

### Advertisements Table

Stores every ad on the platform. Fields include a unique ID, title, description, category, target interest keywords (comma-separated), budget, cost per click, image URL, landing page URL, active status, and timestamps. The category field is indexed for filtering.

### Campaigns Table

Links advertisers to their ad campaigns. Fields include campaign ID, advertiser name, campaign name, total budget, amount spent so far, a foreign key to the associated advertisement, start and end dates, active status, and timestamps.

### Impressions Table

An event log table. Every time an ad is displayed to a user, a row is inserted with the impression ID, user ID (foreign key), ad ID (foreign key), and timestamp. All three lookup fields are indexed because this table is queried heavily for CTR calculations and fraud detection.

### Clicks Table

Similar to impressions — every time a user clicks an ad, a row is inserted with click ID, user ID, ad ID, and timestamp. Also indexed on all lookup fields for fast aggregation queries and time-window fraud checks.

### Relationships

- A user can have many impressions and many clicks (one-to-many).
- An advertisement can have many impressions and many clicks (one-to-many).
- A campaign belongs to one advertisement (many-to-one).
- Impressions and clicks are junction-like event tables that connect users to advertisements with timestamps.

We chose to keep impressions and clicks as separate tables rather than combining them into a single "events" table. This makes queries simpler — calculating CTR is just dividing the count of rows in clicks by the count in impressions for a given ad. It also makes fraud detection easier, since we only need to query the clicks table with time-window filters.

---

## 6. Technology Stack

### Python

We chose Python as the core language because of its rich ecosystem for both web development and machine learning. The recommendation engine uses scikit-learn, the API uses FastAPI, and the dashboard uses Streamlit — all Python libraries that integrate seamlessly.

### FastAPI

FastAPI is a modern web framework that automatically generates interactive API documentation (Swagger UI). It supports dependency injection, which we use for authentication — every protected endpoint automatically extracts and validates the JWT token. It is also one of the fastest Python web frameworks available, which matters for an ad delivery system where latency is critical.

### SQLAlchemy + SQLite

SQLAlchemy provides an ORM layer so we can work with database tables as Python classes. This keeps our code clean and database-agnostic — the same code works with SQLite (for development) or PostgreSQL (for production). SQLite was chosen as the default because it requires zero setup — no server installation, no configuration, just a single file.

### scikit-learn

We use three specific components from scikit-learn: TfidfVectorizer for converting interest text into numerical vectors, cosine_similarity for measuring how similar two vectors are, and KMeans for clustering users into segments. These are well-tested, production-grade implementations that we can rely on for correct results.

### Streamlit + Plotly

Streamlit lets us build an interactive web dashboard with pure Python — no HTML, CSS, or JavaScript needed. Plotly provides the interactive charts (area charts, bar charts, pie charts). Together they give us a professional-looking analytics interface with minimal code.

### JWT Authentication (python-jose + passlib)

python-jose handles creating and verifying JSON Web Tokens. passlib with bcrypt handles password hashing. These are industry-standard approaches — bcrypt is deliberately slow to make brute-force attacks impractical, and JWT tokens are stateless so the server does not need to maintain session storage.

### Pandas + NumPy

Pandas is used in the analytics module for data aggregation (grouping impressions by date, calculating per-ad metrics). NumPy handles the matrix operations inside the recommendation engine when combining feature vectors for clustering.

---

## 7. Implementation Details with Screenshots

The project runs as two services: the FastAPI backend (serving the REST API on port 8001) and the Streamlit dashboard (serving the analytics frontend on port 8501).

### API Documentation

FastAPI automatically generates a Swagger UI page where every endpoint can be tested interactively. The screenshot below shows all endpoint groups — Authentication, Users, Ads, Campaigns, Recommendations, Analytics, and Health.

![Swagger UI](docs/screenshots/swagger_ui.png)

### Dashboard — Overview

The overview page shows six key metrics at a glance (impressions, clicks, CTR, active ads, campaigns, and total users), a line chart of impressions over time, a donut chart of ad categories, and a horizontal bar chart of top-performing ads ranked by CTR.

![Dashboard Overview](docs/screenshots/dashboard_overview.png)

### Dashboard — Campaigns and Ads

This page provides a detailed table of all advertisements with their impressions, clicks, CTR, budget, and spend. Users can filter by category and sort by any metric. Below the table is a grouped bar chart comparing budget allocation versus actual spend for each ad.

![Dashboard Campaigns](docs/screenshots/dashboard_campaigns.png)

### Dashboard — Audience

The audience page shows user demographics — an age distribution histogram, a gender breakdown donut chart, role counts (users, advertisers, admins), and a directory table listing all users with their details.

![Dashboard Audience](docs/screenshots/dashboard_audience.png)

### Dashboard — Activity Log

This page displays the most recent click events in a table and shows impression distribution by day of the week as a bar chart, helping identify patterns in user engagement.

![Dashboard Activity](docs/screenshots/dashboard_activity.png)

### Testing

We have 31 automated tests covering all major functionality — user registration and login, ad CRUD operations, recommendation accuracy, and analytics tracking. All tests pass successfully.

---

## 8. Future Scope

**Real-time bidding** — Currently, ad selection is based on scoring. A real production system would implement an auction where advertisers bid in real time for each impression, and the highest bidder wins the slot.

**Deep learning recommendations** — Our TF-IDF + cosine similarity approach works well for keyword matching, but neural collaborative filtering or transformer-based models could capture more nuanced user preferences that go beyond explicit interest keywords.

**Caching with Redis** — Recommendation results could be cached for a few minutes so that repeated requests for the same user do not require re-scoring all ads every time. This would significantly reduce response latency under load.

**Event streaming with Kafka** — Instead of writing impressions and clicks directly to the database on every request, events could be published to a Kafka topic and consumed asynchronously. This decouples the write path from the read path and makes the system more resilient to database slowdowns.

**Containerization** — Packaging the API and dashboard into Docker containers with a Docker Compose file would make deployment reproducible across different environments.

**Geo-targeting and time-based targeting** — Showing ads based on the user's location or the time of day would make recommendations even more relevant (for example, food delivery ads during lunch hours).

**Privacy compliance** — A production system would need consent management for GDPR/CCPA compliance and data anonymization pipelines to protect user privacy.

---

## 9. Descriptive Questions

### Q1. Requirements Analysis

The functional requirements of AdSmart include user registration with email/password authentication, user profile management with demographic fields, CRUD operations for advertisements and campaigns, personalized ad delivery based on user interests, impression and click event tracking, analytics reporting with CTR calculations, click fraud detection, user segmentation, and role-based access control across all endpoints.

The non-functional requirements focus on latency, availability, security, and accuracy. The recommendation engine must respond quickly because in a real ad system, the entire decision pipeline — from receiving a page request to selecting and serving an ad — must complete in under 100 milliseconds. Any delay means the ad slot might load empty or with a generic fallback, which wastes the impression opportunity. Low latency is critical because users perceive slow-loading ads as poor site performance, which increases bounce rates. Advertisers, who pay per impression or per click, lose value when the system cannot respond fast enough to participate in real-time auctions. For our academic implementation, we achieve low latency by keeping ML inference in-process (no network calls to a separate model server) and by pre-computing CTR and popularity scores when the engine initializes.

### Q2. System Architecture Design

The AdSmart architecture has four layers. The client layer includes web browsers, mobile apps, and the Streamlit dashboard. The API gateway layer is a FastAPI application with CORS and logging middleware. The service layer contains all business logic — user management, ad management, analytics, the recommendation engine, fraud detection, and user segmentation. The data layer uses SQLAlchemy ORM to abstract the database.

User profiling works by storing each user's interests as comma-separated text at registration time. When a recommendation is requested, the engine fetches this text and vectorizes it. The recommendation engine scores all active ads against the user profile and returns the best match. The analytics system records every impression and click, feeding CTR data back into the recommendation engine for future scoring. Fraud detection intercepts click events before they are persisted, checking time-windowed thresholds. The dashboard reads aggregated data for visualization. Each subsystem communicates through the service layer — routers call services, services call the database, and the recommendation engine calls analytics data for CTR scores.

### Q3. Core Workflow / Processing Logic

When a client requests a personalized ad, the flow is: the API verifies the JWT token, the recommendation engine loads the user's profile and all active ads, it scores each ad by computing TF-IDF cosine similarity for interest matching plus historical CTR plus normalized popularity, it sorts by score and returns the top result, and an impression is recorded. When the user clicks the ad, the system runs a fraud check (looking for rapid or high-frequency clicking patterns), and if the click is legitimate, it is recorded. This click data then feeds back into future CTR calculations, creating a feedback loop where the system continuously improves its selections based on real engagement data.

Engagement tracking uses two event tables: impressions (ad was shown) and clicks (ad was clicked). CTR is computed as clicks divided by impressions for each ad. The analytics module aggregates this data into reports showing per-ad performance, category breakdowns, time trends, and top performers. The dashboard visualizes these metrics with interactive charts.

### Q4. Database Design (SQL/NoSQL)

We use a relational SQL design with five tables: users, advertisements, campaigns, impressions, and clicks. Users and advertisements are the core entities. Impressions and clicks are event tables that record interactions between users and ads, each with a timestamp and foreign keys to both the user and ad involved. Campaigns are a management layer linking advertiser names to specific ads with budgets and date ranges.

The schema follows third normal form — every non-key column depends only on the primary key. We index foreign keys and timestamp columns on the event tables because they are queried with time-window filters for fraud detection and aggregated for CTR calculations. Interests are stored as comma-separated text rather than in a separate junction table because the recommendation engine consumes them as a single text string for TF-IDF vectorization anyway.

For a NoSQL alternative, MongoDB would store users and ads as documents (with interests as arrays instead of comma-separated text) and impressions/clicks as time-series collections that can be sharded by timestamp for horizontal scaling. This would handle high-throughput event ingestion better than a single-file SQLite database.

### Q5. Python-based Algorithm and Implementation

The recommendation algorithm uses a weighted multi-factor scoring model. For each user-ad pair, we compute three scores. The interest match score uses scikit-learn's TfidfVectorizer to convert the user's interest text and the ad's target keyword text into numerical vectors, then computes cosine similarity between them — this gives a number between 0 (no overlap) and 1 (perfect match). The CTR score divides the ad's total clicks by its total impressions, capped at 1.0. The popularity score divides the ad's impression count by the maximum impression count across all ads.

These three scores are combined as: final score = 0.5 times interest match + 0.3 times CTR + 0.2 times popularity. The 50% weight on interest match ensures relevance is the primary factor. The 30% weight on CTR rewards ads that users actually engage with. The 20% weight on popularity gives a small boost to well-known ads, helping new users discover broadly appealing content. All active ads are scored, sorted by final score, and the top result is returned as the recommendation.

TF-IDF (Term Frequency-Inverse Document Frequency) works by assigning higher weights to words that are distinctive. If a user's interests include "machine learning" and an ad targets "machine learning, AI, data science," the shared terms get high similarity scores. Common words like "the" or "and" are filtered out as stop words. Cosine similarity measures the angle between the resulting vectors — identical directions mean perfect match, perpendicular directions mean no relationship.

### Q6. Scalability and Fault Tolerance

The current implementation runs as a single process with SQLite, which is appropriate for academic demonstration but would not handle production-scale traffic. To scale to billions of requests, the API layer would be deployed as multiple stateless pods behind a load balancer — since authentication uses JWT tokens (which are self-contained), any pod can handle any request without shared session state. The recommendation engine would pre-compute candidate sets and cache results in Redis with a short TTL, avoiding re-scoring on every request. Event writes (impressions and clicks) would go through Kafka rather than direct database inserts, decoupling the high-throughput write path from the database and providing durability through Kafka's replicated log. The analytics database would move to a columnar store like ClickHouse for fast aggregation queries.

For fault tolerance, the stateless JWT design means pod failures do not cause session loss. The recommendation engine gracefully returns a fallback when it encounters missing data rather than crashing. Fraud detection is isolated — if it fails, clicks are still recorded rather than blocking revenue events. In a production deployment, PostgreSQL streaming replication would provide automatic failover with near-zero data loss, and Kafka's durable log ensures no impression or click events are lost even if downstream consumers are temporarily unavailable.

---

> **Prepared by:** AdSmart Project Team
> **Date:** June 2026
