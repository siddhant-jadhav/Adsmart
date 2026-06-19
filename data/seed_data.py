"""
Seed Data Script

Populates the database with realistic sample data for demonstration:
- 20 users with diverse demographics
- 15 advertisements across 7 categories
- 5 advertising campaigns
- ~200 impressions and ~60 clicks

Run: python -m data.seed_data
"""

import sys
import os
import random
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, init_db
from app.models.user import User
from app.models.advertisement import Advertisement
from app.models.campaign import Campaign
from app.models.impression import Impression
from app.models.click import Click
from app.services.user_service import UserService
from app.services import mongo_sync

# ── Sample Data ──────────────────────────────────────────────────────────────

USERS = [
    {"name": "Alice Johnson", "email": "alice@example.com", "password": "password123", "age": 25, "gender": "female", "location": "New York, US", "interests": "technology,gadgets,programming,ai", "role": "user"},
    {"name": "Bob Smith", "email": "bob@example.com", "password": "password123", "age": 32, "gender": "male", "location": "San Francisco, US", "interests": "sports,fitness,running,basketball", "role": "user"},
    {"name": "Carol Williams", "email": "carol@example.com", "password": "password123", "age": 28, "gender": "female", "location": "London, UK", "interests": "fashion,beauty,shopping,lifestyle", "role": "user"},
    {"name": "David Brown", "email": "david@example.com", "password": "password123", "age": 45, "gender": "male", "location": "Toronto, CA", "interests": "finance,investing,stocks,crypto", "role": "advertiser"},
    {"name": "Eva Martinez", "email": "eva@example.com", "password": "password123", "age": 22, "gender": "female", "location": "Barcelona, ES", "interests": "travel,photography,food,culture", "role": "user"},
    {"name": "Frank Lee", "email": "frank@example.com", "password": "password123", "age": 35, "gender": "male", "location": "Seoul, KR", "interests": "technology,gaming,esports,streaming", "role": "user"},
    {"name": "Grace Kim", "email": "grace@example.com", "password": "password123", "age": 29, "gender": "female", "location": "Tokyo, JP", "interests": "health,wellness,yoga,meditation", "role": "user"},
    {"name": "Henry Wilson", "email": "henry@example.com", "password": "password123", "age": 40, "gender": "male", "location": "Sydney, AU", "interests": "sports,cricket,outdoor,adventure", "role": "user"},
    {"name": "Iris Chen", "email": "iris@example.com", "password": "password123", "age": 26, "gender": "female", "location": "Shanghai, CN", "interests": "technology,ai,machine learning,data science", "role": "user"},
    {"name": "Jack Thompson", "email": "jack@example.com", "password": "password123", "age": 33, "gender": "male", "location": "Berlin, DE", "interests": "music,concerts,guitar,rock", "role": "user"},
    {"name": "Karen Davis", "email": "karen@example.com", "password": "password123", "age": 38, "gender": "female", "location": "Paris, FR", "interests": "fashion,luxury,design,art", "role": "advertiser"},
    {"name": "Liam O'Brien", "email": "liam@example.com", "password": "password123", "age": 27, "gender": "male", "location": "Dublin, IE", "interests": "food,cooking,restaurants,craft beer", "role": "user"},
    {"name": "Mia Garcia", "email": "mia@example.com", "password": "password123", "age": 24, "gender": "female", "location": "Mexico City, MX", "interests": "travel,adventure,hiking,photography", "role": "user"},
    {"name": "Noah Anderson", "email": "noah@example.com", "password": "password123", "age": 31, "gender": "male", "location": "Chicago, US", "interests": "finance,real estate,entrepreneurship", "role": "user"},
    {"name": "Olivia Taylor", "email": "olivia@example.com", "password": "password123", "age": 23, "gender": "female", "location": "Miami, US", "interests": "beauty,skincare,wellness,fitness", "role": "user"},
    {"name": "Peter Zhang", "email": "peter@example.com", "password": "password123", "age": 36, "gender": "male", "location": "Beijing, CN", "interests": "technology,robotics,engineering,science", "role": "user"},
    {"name": "Quinn Murphy", "email": "quinn@example.com", "password": "password123", "age": 29, "gender": "non-binary", "location": "Portland, US", "interests": "music,art,sustainability,environment", "role": "user"},
    {"name": "Rachel White", "email": "rachel@example.com", "password": "password123", "age": 42, "gender": "female", "location": "Boston, US", "interests": "health,nutrition,parenting,education", "role": "user"},
    {"name": "Samuel King", "email": "samuel@example.com", "password": "password123", "age": 50, "gender": "male", "location": "Houston, US", "interests": "sports,golf,fishing,travel", "role": "user"},
    {"name": "Admin User", "email": "admin@adsmart.dev", "password": "admin123", "age": 30, "gender": "male", "location": "HQ", "interests": "technology,management", "role": "admin"},
]

ADVERTISEMENTS = [
    {"title": "AI-Powered Code Editor Pro", "description": "Next-gen coding with AI assistance. Write code 10x faster.", "category": "technology", "target_interest": "technology,programming,ai,machine learning", "budget": 15000.0, "cost_per_click": 0.75, "landing_url": "https://codeeditor.pro"},
    {"title": "Nike Air Max 2024 Collection", "description": "Run faster, jump higher. New Air Max technology.", "category": "sports", "target_interest": "sports,fitness,running,basketball", "budget": 25000.0, "cost_per_click": 0.50, "landing_url": "https://nike.com/airmax"},
    {"title": "Luxury Fashion Week Pass", "description": "Exclusive access to Paris Fashion Week 2024.", "category": "fashion", "target_interest": "fashion,luxury,design,beauty", "budget": 30000.0, "cost_per_click": 1.20, "landing_url": "https://fashionweek.paris"},
    {"title": "CryptoVault Secure Wallet", "description": "Military-grade security for your digital assets.", "category": "finance", "target_interest": "finance,crypto,investing,stocks", "budget": 20000.0, "cost_per_click": 0.90, "landing_url": "https://cryptovault.io"},
    {"title": "WanderLust Travel Deals", "description": "50% off on adventure trips worldwide.", "category": "travel", "target_interest": "travel,adventure,photography,culture", "budget": 18000.0, "cost_per_click": 0.60, "landing_url": "https://wanderlust.travel"},
    {"title": "GamerZone RTX 5090 Bundle", "description": "Ultimate gaming setup with RTX 5090 and 4K monitor.", "category": "technology", "target_interest": "gaming,esports,technology,streaming", "budget": 22000.0, "cost_per_click": 0.85, "landing_url": "https://gamerzone.gg"},
    {"title": "ZenLife Meditation App", "description": "Find peace in 10 minutes a day with guided meditation.", "category": "health", "target_interest": "health,wellness,meditation,yoga", "budget": 10000.0, "cost_per_click": 0.35, "landing_url": "https://zenlife.app"},
    {"title": "FoodieBox Meal Kits", "description": "Chef-curated meal kits delivered to your door.", "category": "food", "target_interest": "food,cooking,restaurants,nutrition", "budget": 12000.0, "cost_per_click": 0.45, "landing_url": "https://foodiebox.co"},
    {"title": "CloudLearn Python Masterclass", "description": "From zero to hero in Python. 50+ hours of content.", "category": "technology", "target_interest": "technology,programming,data science,ai", "budget": 8000.0, "cost_per_click": 0.55, "landing_url": "https://cloudlearn.io/python"},
    {"title": "SportsBet Premier League", "description": "Live odds on every Premier League match.", "category": "sports", "target_interest": "sports,football,cricket,betting", "budget": 35000.0, "cost_per_click": 1.50, "landing_url": "https://sportsbet.com/pl"},
    {"title": "EcoWear Sustainable Fashion", "description": "Look good, feel good, do good. 100% sustainable clothing.", "category": "fashion", "target_interest": "fashion,sustainability,environment,lifestyle", "budget": 14000.0, "cost_per_click": 0.65, "landing_url": "https://ecowear.fashion"},
    {"title": "InvestSmart Portfolio Manager", "description": "AI-driven portfolio management for smart investors.", "category": "finance", "target_interest": "finance,investing,stocks,real estate", "budget": 28000.0, "cost_per_click": 1.10, "landing_url": "https://investsmart.ai"},
    {"title": "FitTrack Pro Smartwatch", "description": "Advanced health monitoring with 30-day battery life.", "category": "health", "target_interest": "health,fitness,wellness,technology", "budget": 16000.0, "cost_per_click": 0.70, "landing_url": "https://fittrack.pro"},
    {"title": "SkyHigh Drone Photography Kit", "description": "Professional aerial photography made easy.", "category": "technology", "target_interest": "technology,photography,gadgets,adventure", "budget": 19000.0, "cost_per_click": 0.80, "landing_url": "https://skyhigh.drones"},
    {"title": "MusicStream Premium Family", "description": "Unlimited music for the whole family. Hi-Fi quality.", "category": "entertainment", "target_interest": "music,streaming,entertainment,concerts", "budget": 11000.0, "cost_per_click": 0.40, "landing_url": "https://musicstream.premium"},
]

CAMPAIGNS = [
    {"advertiser_name": "TechCorp Inc.", "campaign_name": "Summer Tech Sale 2024", "budget": 50000.0, "ad_id": 1},
    {"advertiser_name": "Nike International", "campaign_name": "Air Max Launch Campaign", "budget": 75000.0, "ad_id": 2},
    {"advertiser_name": "Paris Fashion House", "campaign_name": "Fashion Week Promotion", "budget": 45000.0, "ad_id": 3},
    {"advertiser_name": "CryptoVault Labs", "campaign_name": "Security Awareness Q4", "budget": 30000.0, "ad_id": 4},
    {"advertiser_name": "WanderLust Co.", "campaign_name": "Holiday Travel Deals", "budget": 40000.0, "ad_id": 5},
]


def seed_database():
    """Populate the database with sample data."""
    print("🚀 Starting database seed...")

    # Initialize database
    init_db()
    db = SessionLocal()

    try:
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"⚠️  Database already has {existing_users} users. Skipping seed.")
            print("   To re-seed, delete the adsmart.db file and run again.")
            return

        # ── Create Users ─────────────────────────────────────────────────
        print("👥 Creating users...")
        import bcrypt

        created_users = []
        for user_data in USERS:
            password_bytes = user_data["password"].encode("utf-8")
            hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")
            user = User(
                name=user_data["name"],
                email=user_data["email"],
                hashed_password=hashed,
                age=user_data["age"],
                gender=user_data["gender"],
                location=user_data["location"],
                interests=user_data["interests"],
                role=user_data["role"],
            )
            db.add(user)
            created_users.append(user)
        db.commit()
        print(f"   ✅ Created {len(created_users)} users")

        # ── Create Advertisements ────────────────────────────────────────
        print("📢 Creating advertisements...")
        created_ads = []
        for ad_data in ADVERTISEMENTS:
            ad = Advertisement(**ad_data)
            db.add(ad)
            created_ads.append(ad)
        db.commit()
        print(f"   ✅ Created {len(created_ads)} advertisements")

        # ── Create Campaigns ─────────────────────────────────────────────
        print("📋 Creating campaigns...")
        created_campaigns = []
        for camp_data in CAMPAIGNS:
            campaign = Campaign(
                advertiser_name=camp_data["advertiser_name"],
                campaign_name=camp_data["campaign_name"],
                budget=camp_data["budget"],
                ad_id=camp_data["ad_id"],
                start_date=datetime.utcnow().date(),
                end_date=(datetime.utcnow() + timedelta(days=90)).date(),
            )
            db.add(campaign)
            created_campaigns.append(campaign)
        db.commit()
        print(f"   ✅ Created {len(created_campaigns)} campaigns")

        # Refresh to get IDs
        for u in created_users:
            db.refresh(u)
        for a in created_ads:
            db.refresh(a)

        # ── Generate Impressions ─────────────────────────────────────────
        print("👁️  Generating impressions...")
        user_ids = [u.id for u in created_users]
        ad_ids = [a.id for a in created_ads]
        impressions_count = 0

        for _ in range(200):
            imp = Impression(
                user_id=random.choice(user_ids),
                ad_id=random.choice(ad_ids),
                timestamp=datetime.utcnow() - timedelta(
                    days=random.randint(0, 30),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                ),
            )
            db.add(imp)
            impressions_count += 1
        db.commit()
        print(f"   ✅ Generated {impressions_count} impressions")

        # ── Generate Clicks ──────────────────────────────────────────────
        print("🖱️  Generating clicks...")
        clicks_count = 0

        for _ in range(60):
            click = Click(
                user_id=random.choice(user_ids),
                ad_id=random.choice(ad_ids),
                timestamp=datetime.utcnow() - timedelta(
                    days=random.randint(0, 30),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                ),
            )
            db.add(click)
            clicks_count += 1
        db.commit()
        print(f"   ✅ Generated {clicks_count} clicks")

        # ── Summary ──────────────────────────────────────────────────────
        print()
        print("=" * 50)
        print("Database seeded successfully!")
        print("=" * 50)
        print(f"   Users:        {len(created_users)}")
        print(f"   Ads:          {len(created_ads)}")
        print(f"   Campaigns:    {len(created_campaigns)}")
        print(f"   Impressions:  {impressions_count}")
        print(f"   Clicks:       {clicks_count}")
        print()

        # ── Sync to MongoDB ──────────────────────────────────────────────
        print("Syncing to MongoDB...")
        # Collect all impressions and clicks from the DB
        all_impressions = db.query(Impression).all()
        all_clicks = db.query(Click).all()
        ok = mongo_sync.seed_all(
            created_users, created_ads, created_campaigns,
            all_impressions, all_clicks
        )
        if ok:
            print("   MongoDB synced successfully!")
        else:
            print("   MongoDB sync skipped (not available or failed).")
            print("   SQLite data is intact.")
        print()

        print("Admin Login:")
        print("   Email:    admin@adsmart.dev")
        print("   Password: admin123")
        print()
        print("Start the API: uvicorn app.main:app --reload")
        print("Start Dashboard: streamlit run dashboard/streamlit_app.py")

    except Exception as e:
        db.rollback()
        print(f"❌ Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
