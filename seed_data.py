"""
Virale — Mock Data Seeder
===========================
Populates all 5 DynamoDB tables with realistic demo data that matches
the schema defined in DATABASE.md.

Usage:
    pip install boto3
    python seed_data.py                      # uses default region (ap-south-1)
    python seed_data.py --region ap-south-1   # custom region
    python seed_data.py --delete              # remove all seeded data
"""

import boto3
import argparse
import sys
import uuid
from datetime import datetime, timedelta
from decimal import Decimal

# ─────────────────────────────────────────────────────────────
# Mock Data — matches DATABASE.md schema exactly
# ─────────────────────────────────────────────────────────────

NOW = datetime.utcnow().isoformat()


def ts(days_ago=0):
    """Generate ISO timestamp N days ago."""
    return (datetime.utcnow() - timedelta(days=days_ago)).isoformat()


def date_str(days_ago=0):
    """Generate YYYY-MM-DD string N days ago."""
    return (datetime.utcnow() - timedelta(days=days_ago)).strftime("%Y-%m-%d")


# ── 1. Users ─────────────────────────────────────────────────

USERS = [
    {
        "userId": "demo-user-001",
        "email": "rahul@virale.app",
        "name": "Rahul Sharma",
        "avatarUrl": "https://i.pravatar.cc/150?u=rahul",
        "createdAt": ts(30),
        "updatedAt": ts(1),
    },
    {
        "userId": "demo-user-002",
        "email": "priya@virale.app",
        "name": "Priya Patel",
        "avatarUrl": "https://i.pravatar.cc/150?u=priya",
        "createdAt": ts(25),
        "updatedAt": ts(2),
    },
    {
        "userId": "demo-user-003",
        "email": "amit@virale.app",
        "name": "Amit Deshmukh",
        "avatarUrl": "https://i.pravatar.cc/150?u=amit",
        "createdAt": ts(20),
        "updatedAt": ts(3),
    },
    {
        "userId": "demo-user-004",
        "email": "sneha@virale.app",
        "name": "Sneha Iyer",
        "avatarUrl": "https://i.pravatar.cc/150?u=sneha",
        "createdAt": ts(15),
        "updatedAt": ts(5),
    },
    {
        "userId": "demo-user-005",
        "email": "vikram@virale.app",
        "name": "Vikram Singh",
        "avatarUrl": "https://i.pravatar.cc/150?u=vikram",
        "createdAt": ts(10),
        "updatedAt": ts(1),
    },
]

# ── 2. Campaigns ─────────────────────────────────────────────

CAMPAIGNS = [
    {
        "userId": "demo-user-001",
        "campaignId": "camp-001",
        "name": "Summer Fitness Blitz",
        "status": "active",
        "budget": Decimal("50000"),
        "spent": Decimal("18500"),
        "state": "maharashtra",
        "category": "fitness",
        "content": "Crush your summer goals with our premium protein shakes!",
        "adaptedContent": "इस गर्मी में धमाल मचाओ! 💪 #FitMumbai",
        "selectedInfluencers": ["inf-001", "inf-002"],
        "selectedTrends": ["trend-001", "trend-003"],
        "startDate": ts(14),
        "endDate": ts(-16),
        "createdAt": ts(15),
        "updatedAt": ts(1),
    },
    {
        "userId": "demo-user-001",
        "campaignId": "camp-002",
        "name": "Diwali Fashion Sale",
        "status": "draft",
        "budget": Decimal("75000"),
        "spent": Decimal("0"),
        "state": "delhi",
        "category": "fashion",
        "content": "Sparkle this Diwali with our exclusive collection",
        "adaptedContent": "",
        "selectedInfluencers": [],
        "selectedTrends": [],
        "startDate": "",
        "endDate": "",
        "createdAt": ts(5),
        "updatedAt": ts(5),
    },
    {
        "userId": "demo-user-001",
        "campaignId": "camp-003",
        "name": "Organic Food Launch",
        "status": "completed",
        "budget": Decimal("30000"),
        "spent": Decimal("28750"),
        "state": "karnataka",
        "category": "food",
        "content": "Farm-fresh organic meals delivered to your door!",
        "adaptedContent": "ಸ್ವಾಭಾವಿಕ ಆಹಾರ ನಿಮ್ಮ ಮನೆಗೆ! 🌿 #BengaluruOrganic",
        "selectedInfluencers": ["inf-005", "inf-006"],
        "selectedTrends": ["trend-005"],
        "startDate": ts(45),
        "endDate": ts(15),
        "createdAt": ts(50),
        "updatedAt": ts(15),
    },
    {
        "userId": "demo-user-002",
        "campaignId": "camp-004",
        "name": "Tech Gadget Reviews",
        "status": "active",
        "budget": Decimal("100000"),
        "spent": Decimal("42000"),
        "state": "tamil_nadu",
        "category": "technology",
        "content": "Unbox the future with our latest smart gadgets",
        "adaptedContent": "புதிய தொழில்நுட்ப கேட்ஜெட்! 📱 #ChennaiTech",
        "selectedInfluencers": ["inf-008"],
        "selectedTrends": ["trend-007"],
        "startDate": ts(10),
        "endDate": ts(-20),
        "createdAt": ts(12),
        "updatedAt": ts(2),
    },
    {
        "userId": "demo-user-002",
        "campaignId": "camp-005",
        "name": "Yoga Retreat Promo",
        "status": "paused",
        "budget": Decimal("25000"),
        "spent": Decimal("12000"),
        "state": "kerala",
        "category": "wellness",
        "content": "Find your inner peace at our beachside yoga retreat",
        "adaptedContent": "ശാന്തി കണ്ടെത്തൂ 🧘 #KeralaYoga",
        "selectedInfluencers": ["inf-012"],
        "selectedTrends": ["trend-010"],
        "startDate": ts(20),
        "endDate": ts(-10),
        "createdAt": ts(22),
        "updatedAt": ts(8),
    },
    {
        "userId": "demo-user-003",
        "campaignId": "camp-006",
        "name": "Street Food Festival",
        "status": "active",
        "budget": Decimal("40000"),
        "spent": Decimal("15600"),
        "state": "gujarat",
        "category": "food",
        "content": "Taste the authentic flavors of Gujarat!",
        "adaptedContent": "ગુજરાતનો સ્વાદ માણો! 🍛 #AhmedabadFoodie",
        "selectedInfluencers": ["inf-015", "inf-016"],
        "selectedTrends": ["trend-012"],
        "startDate": ts(7),
        "endDate": ts(-23),
        "createdAt": ts(10),
        "updatedAt": ts(1),
    },
    {
        "userId": "demo-user-004",
        "campaignId": "camp-007",
        "name": "Music Academy Launch",
        "status": "draft",
        "budget": Decimal("35000"),
        "spent": Decimal("0"),
        "state": "west_bengal",
        "category": "education",
        "content": "Learn music from India's finest classical artists",
        "adaptedContent": "",
        "selectedInfluencers": [],
        "selectedTrends": [],
        "startDate": "",
        "endDate": "",
        "createdAt": ts(3),
        "updatedAt": ts(3),
    },
    {
        "userId": "demo-user-005",
        "campaignId": "camp-008",
        "name": "Cricket Gear Store",
        "status": "active",
        "budget": Decimal("60000"),
        "spent": Decimal("22000"),
        "state": "rajasthan",
        "category": "sports",
        "content": "Gear up for IPL season with our premium equipment!",
        "adaptedContent": "IPL का मज़ा, राजस्थान का जज़्बा! 🏏 #JaipurCricket",
        "selectedInfluencers": ["inf-018"],
        "selectedTrends": ["trend-014"],
        "startDate": ts(5),
        "endDate": ts(-25),
        "createdAt": ts(7),
        "updatedAt": ts(1),
    },
]

# ── 3. Trends ────────────────────────────────────────────────

TRENDS = [
    {
        "state": "maharashtra",
        "trendId": "trend-001",
        "name": "#FitMumbai Summer Challenge",
        "badge": "Fitness",
        "alignmentScore": Decimal("92"),
        "timing": "Hot in Mumbai • 24h",
        "description": "Mumbai fitness enthusiasts are sharing their summer workout transformations",
        "category": "fitness",
        "reach": Decimal("2400000"),
        "expiresAt": ts(-2),
        "createdAt": ts(1),
    },
    {
        "state": "maharashtra",
        "trendId": "trend-002",
        "name": "#PuneStartupLife",
        "badge": "Business",
        "alignmentScore": Decimal("78"),
        "timing": "Growing in Pune • 48h",
        "description": "Pune's startup ecosystem is buzzing with innovation and co-working culture",
        "category": "technology",
        "reach": Decimal("1200000"),
        "expiresAt": ts(-3),
        "createdAt": ts(2),
    },
    {
        "state": "maharashtra",
        "trendId": "trend-003",
        "name": "#MumbaiStreetFood",
        "badge": "Food",
        "alignmentScore": Decimal("85"),
        "timing": "Viral in Mumbai • 12h",
        "description": "Street food tours in Mumbai gaining massive social media traction",
        "category": "food",
        "reach": Decimal("3100000"),
        "expiresAt": ts(-1),
        "createdAt": ts(0),
    },
    {
        "state": "karnataka",
        "trendId": "trend-004",
        "name": "#BengaluruRunners",
        "badge": "Fitness",
        "alignmentScore": Decimal("88"),
        "timing": "Hot in Bengaluru • 36h",
        "description": "Running clubs across Bengaluru are organizing weekend marathons",
        "category": "fitness",
        "reach": Decimal("1800000"),
        "expiresAt": ts(-2),
        "createdAt": ts(1),
    },
    {
        "state": "karnataka",
        "trendId": "trend-005",
        "name": "#OrganicBengaluru",
        "badge": "Food",
        "alignmentScore": Decimal("90"),
        "timing": "Growing in Bengaluru • 48h",
        "description": "Organic farm-to-table restaurants trending in Bengaluru's food scene",
        "category": "food",
        "reach": Decimal("980000"),
        "expiresAt": ts(-3),
        "createdAt": ts(2),
    },
    {
        "state": "tamil_nadu",
        "trendId": "trend-006",
        "name": "#ChennaiBookClub",
        "badge": "Education",
        "alignmentScore": Decimal("72"),
        "timing": "Growing • 72h",
        "description": "Book club movement sweeping through Chennai's literary circles",
        "category": "education",
        "reach": Decimal("650000"),
        "expiresAt": ts(-5),
        "createdAt": ts(3),
    },
    {
        "state": "tamil_nadu",
        "trendId": "trend-007",
        "name": "#ChennaiTechWeek",
        "badge": "Technology",
        "alignmentScore": Decimal("95"),
        "timing": "Hot in Chennai • 24h",
        "description": "Annual technology conference showcasing AI and startup demos",
        "category": "technology",
        "reach": Decimal("2900000"),
        "expiresAt": ts(-1),
        "createdAt": ts(0),
    },
    {
        "state": "delhi",
        "trendId": "trend-008",
        "name": "#DelhiFashionWeek",
        "badge": "Fashion",
        "alignmentScore": Decimal("94"),
        "timing": "Viral in Delhi • 12h",
        "description": "Delhi Fashion Week highlights featuring emerging Indian designers",
        "category": "fashion",
        "reach": Decimal("4200000"),
        "expiresAt": ts(-1),
        "createdAt": ts(0),
    },
    {
        "state": "delhi",
        "trendId": "trend-009",
        "name": "#DelhiStreetStyle",
        "badge": "Fashion",
        "alignmentScore": Decimal("81"),
        "timing": "Growing • 48h",
        "description": "Street style photography trending around Connaught Place and Hauz Khas",
        "category": "fashion",
        "reach": Decimal("1600000"),
        "expiresAt": ts(-3),
        "createdAt": ts(2),
    },
    {
        "state": "kerala",
        "trendId": "trend-010",
        "name": "#KeralaAyurveda",
        "badge": "Wellness",
        "alignmentScore": Decimal("91"),
        "timing": "Hot in Kerala • 36h",
        "description": "Ayurvedic wellness tourism booming in Kerala's backwater resorts",
        "category": "wellness",
        "reach": Decimal("1400000"),
        "expiresAt": ts(-2),
        "createdAt": ts(1),
    },
    {
        "state": "gujarat",
        "trendId": "trend-011",
        "name": "#NavratriVibes",
        "badge": "Culture",
        "alignmentScore": Decimal("96"),
        "timing": "Viral in Gujarat • 6h",
        "description": "Navratri celebrations with garba dance videos going viral",
        "category": "culture",
        "reach": Decimal("5500000"),
        "expiresAt": ts(0),
        "createdAt": ts(0),
    },
    {
        "state": "gujarat",
        "trendId": "trend-012",
        "name": "#AhmedabadFoodie",
        "badge": "Food",
        "alignmentScore": Decimal("87"),
        "timing": "Growing • 24h",
        "description": "Ahmedabad's famous khaman and dhokla stalls reviewed by food bloggers",
        "category": "food",
        "reach": Decimal("1100000"),
        "expiresAt": ts(-1),
        "createdAt": ts(0),
    },
    {
        "state": "west_bengal",
        "trendId": "trend-013",
        "name": "#KolkataArts",
        "badge": "Culture",
        "alignmentScore": Decimal("83"),
        "timing": "Growing in Kolkata • 48h",
        "description": "Art galleries and cultural festivals in Kolkata attract young audience",
        "category": "culture",
        "reach": Decimal("920000"),
        "expiresAt": ts(-3),
        "createdAt": ts(2),
    },
    {
        "state": "rajasthan",
        "trendId": "trend-014",
        "name": "#JaipurIPL",
        "badge": "Sports",
        "alignmentScore": Decimal("93"),
        "timing": "Hot in Jaipur • 12h",
        "description": "IPL cricket fever in Jaipur — Rajasthan Royals fan engagement skyrockets",
        "category": "sports",
        "reach": Decimal("3800000"),
        "expiresAt": ts(-1),
        "createdAt": ts(0),
    },
    {
        "state": "punjab",
        "trendId": "trend-015",
        "name": "#PunjabiFoodTour",
        "badge": "Food",
        "alignmentScore": Decimal("89"),
        "timing": "Growing in Punjab • 36h",
        "description": "Food vloggers touring Amritsar's legendary dhabas and street food spots",
        "category": "food",
        "reach": Decimal("2200000"),
        "expiresAt": ts(-2),
        "createdAt": ts(1),
    },
]

# ── 4. Influencers ───────────────────────────────────────────

INFLUENCERS = [
    {
        "state": "maharashtra",
        "influencerId": "inf-001",
        "handle": "@fit_mumbai_raj",
        "name": "Raj Malhotra",
        "cost": Decimal("25000"),
        "followers": Decimal("450000"),
        "engagementRate": Decimal("4.8"),
        "niche": "fitness",
        "avatarUrl": "https://i.pravatar.cc/150?u=raj",
        "createdAt": ts(60),
    },
    {
        "state": "maharashtra",
        "influencerId": "inf-002",
        "handle": "@mumbai_foodie_nisha",
        "name": "Nisha Kulkarni",
        "cost": Decimal("35000"),
        "followers": Decimal("680000"),
        "engagementRate": Decimal("5.2"),
        "niche": "food",
        "avatarUrl": "https://i.pravatar.cc/150?u=nisha",
        "createdAt": ts(55),
    },
    {
        "state": "maharashtra",
        "influencerId": "inf-003",
        "handle": "@pune_techie_arjun",
        "name": "Arjun Patil",
        "cost": Decimal("15000"),
        "followers": Decimal("220000"),
        "engagementRate": Decimal("6.1"),
        "niche": "technology",
        "avatarUrl": "https://i.pravatar.cc/150?u=arjun",
        "createdAt": ts(50),
    },
    {
        "state": "maharashtra",
        "influencerId": "inf-004",
        "handle": "@bollywood_style_meera",
        "name": "Meera Joshi",
        "cost": Decimal("80000"),
        "followers": Decimal("1200000"),
        "engagementRate": Decimal("3.9"),
        "niche": "fashion",
        "avatarUrl": "https://i.pravatar.cc/150?u=meera",
        "createdAt": ts(90),
    },
    {
        "state": "karnataka",
        "influencerId": "inf-005",
        "handle": "@bengaluru_organic_kavi",
        "name": "Kavitha Rao",
        "cost": Decimal("20000"),
        "followers": Decimal("310000"),
        "engagementRate": Decimal("5.7"),
        "niche": "food",
        "avatarUrl": "https://i.pravatar.cc/150?u=kavi",
        "createdAt": ts(45),
    },
    {
        "state": "karnataka",
        "influencerId": "inf-006",
        "handle": "@blr_runner_suresh",
        "name": "Suresh Gowda",
        "cost": Decimal("18000"),
        "followers": Decimal("280000"),
        "engagementRate": Decimal("6.3"),
        "niche": "fitness",
        "avatarUrl": "https://i.pravatar.cc/150?u=suresh",
        "createdAt": ts(40),
    },
    {
        "state": "karnataka",
        "influencerId": "inf-007",
        "handle": "@tech_blr_anil",
        "name": "Anil Kumar",
        "cost": Decimal("45000"),
        "followers": Decimal("520000"),
        "engagementRate": Decimal("4.5"),
        "niche": "technology",
        "avatarUrl": "https://i.pravatar.cc/150?u=anil",
        "createdAt": ts(35),
    },
    {
        "state": "tamil_nadu",
        "influencerId": "inf-008",
        "handle": "@chennai_tech_deepa",
        "name": "Deepa Venkatesh",
        "cost": Decimal("55000"),
        "followers": Decimal("740000"),
        "engagementRate": Decimal("4.2"),
        "niche": "technology",
        "avatarUrl": "https://i.pravatar.cc/150?u=deepa",
        "createdAt": ts(70),
    },
    {
        "state": "tamil_nadu",
        "influencerId": "inf-009",
        "handle": "@madras_foodie_kumar",
        "name": "Kumar Rajan",
        "cost": Decimal("22000"),
        "followers": Decimal("390000"),
        "engagementRate": Decimal("5.5"),
        "niche": "food",
        "avatarUrl": "https://i.pravatar.cc/150?u=kumar",
        "createdAt": ts(65),
    },
    {
        "state": "delhi",
        "influencerId": "inf-010",
        "handle": "@delhi_fashion_zara",
        "name": "Zara Malik",
        "cost": Decimal("95000"),
        "followers": Decimal("1500000"),
        "engagementRate": Decimal("3.6"),
        "niche": "fashion",
        "avatarUrl": "https://i.pravatar.cc/150?u=zara",
        "createdAt": ts(80),
    },
    {
        "state": "delhi",
        "influencerId": "inf-011",
        "handle": "@delhi_street_bites",
        "name": "Rohan Khanna",
        "cost": Decimal("28000"),
        "followers": Decimal("410000"),
        "engagementRate": Decimal("5.8"),
        "niche": "food",
        "avatarUrl": "https://i.pravatar.cc/150?u=rohan",
        "createdAt": ts(50),
    },
    {
        "state": "kerala",
        "influencerId": "inf-012",
        "handle": "@kerala_yoga_lakshmi",
        "name": "Lakshmi Nair",
        "cost": Decimal("30000"),
        "followers": Decimal("520000"),
        "engagementRate": Decimal("5.1"),
        "niche": "wellness",
        "avatarUrl": "https://i.pravatar.cc/150?u=lakshmi",
        "createdAt": ts(55),
    },
    {
        "state": "kerala",
        "influencerId": "inf-013",
        "handle": "@kochi_travel_thomas",
        "name": "Thomas Kurian",
        "cost": Decimal("20000"),
        "followers": Decimal("340000"),
        "engagementRate": Decimal("6.0"),
        "niche": "travel",
        "avatarUrl": "https://i.pravatar.cc/150?u=thomas",
        "createdAt": ts(45),
    },
    {
        "state": "gujarat",
        "influencerId": "inf-014",
        "handle": "@ahmedabad_biz_dev",
        "name": "Dev Mehta",
        "cost": Decimal("40000"),
        "followers": Decimal("480000"),
        "engagementRate": Decimal("4.6"),
        "niche": "business",
        "avatarUrl": "https://i.pravatar.cc/150?u=dev",
        "createdAt": ts(60),
    },
    {
        "state": "gujarat",
        "influencerId": "inf-015",
        "handle": "@guj_foodie_pooja",
        "name": "Pooja Shah",
        "cost": Decimal("18000"),
        "followers": Decimal("260000"),
        "engagementRate": Decimal("6.5"),
        "niche": "food",
        "avatarUrl": "https://i.pravatar.cc/150?u=pooja",
        "createdAt": ts(40),
    },
    {
        "state": "gujarat",
        "influencerId": "inf-016",
        "handle": "@surat_style_riya",
        "name": "Riya Patel",
        "cost": Decimal("22000"),
        "followers": Decimal("350000"),
        "engagementRate": Decimal("5.4"),
        "niche": "fashion",
        "avatarUrl": "https://i.pravatar.cc/150?u=riya",
        "createdAt": ts(35),
    },
    {
        "state": "west_bengal",
        "influencerId": "inf-017",
        "handle": "@kolkata_culture_ananya",
        "name": "Ananya Bose",
        "cost": Decimal("32000"),
        "followers": Decimal("430000"),
        "engagementRate": Decimal("5.0"),
        "niche": "culture",
        "avatarUrl": "https://i.pravatar.cc/150?u=ananya",
        "createdAt": ts(50),
    },
    {
        "state": "rajasthan",
        "influencerId": "inf-018",
        "handle": "@jaipur_cricket_fan",
        "name": "Manish Rathore",
        "cost": Decimal("28000"),
        "followers": Decimal("580000"),
        "engagementRate": Decimal("5.3"),
        "niche": "sports",
        "avatarUrl": "https://i.pravatar.cc/150?u=manish",
        "createdAt": ts(45),
    },
    {
        "state": "rajasthan",
        "influencerId": "inf-019",
        "handle": "@rajasthan_heritage_nidhi",
        "name": "Nidhi Shekhawat",
        "cost": Decimal("15000"),
        "followers": Decimal("190000"),
        "engagementRate": Decimal("6.8"),
        "niche": "travel",
        "avatarUrl": "https://i.pravatar.cc/150?u=nidhi",
        "createdAt": ts(30),
    },
    {
        "state": "punjab",
        "influencerId": "inf-020",
        "handle": "@punjabi_food_gurpreet",
        "name": "Gurpreet Kaur",
        "cost": Decimal("24000"),
        "followers": Decimal("620000"),
        "engagementRate": Decimal("5.9"),
        "niche": "food",
        "avatarUrl": "https://i.pravatar.cc/150?u=gurpreet",
        "createdAt": ts(55),
    },
]

# ── 5. Analytics (30 days for 2 campaigns) ────────────────────


def generate_analytics():
    """Generate 30 days of daily metrics for camp-001 and camp-004."""
    import random
    random.seed(42)  # reproducible data

    records = []
    for campaign_id in ["camp-001", "camp-004"]:
        base_impressions = 8000 if campaign_id == "camp-001" else 15000
        for day in range(30):
            # Add some variation
            mult = random.uniform(0.6, 1.5)
            impressions = int(base_impressions * mult)
            reach = int(impressions * random.uniform(0.5, 0.8))
            engagement = int(impressions * random.uniform(0.03, 0.08))
            clicks = int(impressions * random.uniform(0.01, 0.04))
            conversions = int(clicks * random.uniform(0.05, 0.15))

            records.append({
                "campaignId": campaign_id,
                "date": date_str(29 - day),
                "impressions": Decimal(str(impressions)),
                "reach": Decimal(str(reach)),
                "engagement": Decimal(str(engagement)),
                "clicks": Decimal(str(clicks)),
                "conversions": Decimal(str(conversions)),
                "createdAt": ts(29 - day),
            })

    return records


ANALYTICS = generate_analytics()


# ─────────────────────────────────────────────────────────────
# Seeder Logic
# ─────────────────────────────────────────────────────────────

TABLE_DATA = {
    "virale-users": USERS,
    "virale-campaigns": CAMPAIGNS,
    "virale-trends": TRENDS,
    "virale-influencers": INFLUENCERS,
    "virale-analytics": ANALYTICS,
}


def seed_tables(region):
    """Write all mock data to DynamoDB tables."""
    dynamodb = boto3.resource("dynamodb", region_name=region)

    for table_name, items in TABLE_DATA.items():
        table = dynamodb.Table(table_name)
        print(f"\n📝 Seeding '{table_name}' with {len(items)} items...")

        written = 0
        with table.batch_writer() as batch:
            for item in items:
                batch.put_item(Item=item)
                written += 1

        print(f"  ✅ Wrote {written} items to '{table_name}'")

    print(f"\n🎉 Done! Seeded {sum(len(v) for v in TABLE_DATA.values())} total items.")


def delete_seed_data(region):
    """Delete all seeded mock data from DynamoDB tables."""
    dynamodb = boto3.resource("dynamodb", region_name=region)

    key_schemas = {
        "virale-users": ["userId"],
        "virale-campaigns": ["userId", "campaignId"],
        "virale-trends": ["state", "trendId"],
        "virale-influencers": ["state", "influencerId"],
        "virale-analytics": ["campaignId", "date"],
    }

    for table_name, items in TABLE_DATA.items():
        table = dynamodb.Table(table_name)
        keys = key_schemas[table_name]
        print(f"\n🗑️  Deleting {len(items)} items from '{table_name}'...")

        deleted = 0
        with table.batch_writer() as batch:
            for item in items:
                key = {k: item[k] for k in keys}
                batch.delete_item(Key=key)
                deleted += 1

        print(f"  ✅ Deleted {deleted} items from '{table_name}'")

    print(f"\n🎉 Done! Removed all seeded data.")


# ─────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Virale DynamoDB data seeder")
    parser.add_argument(
        "--region", default="ap-south-1",
        help="AWS region (default: ap-south-1)",
    )
    parser.add_argument(
        "--delete", action="store_true",
        help="Delete all seeded mock data instead of seeding",
    )
    args = parser.parse_args()

    print(f"🌱 Virale Data Seeder  ·  Region: {args.region}\n")

    if args.delete:
        confirm = input("⚠️  This will DELETE all seeded data. Type 'yes' to confirm: ")
        if confirm.strip().lower() != "yes":
            print("Aborted.")
            sys.exit(0)
        delete_seed_data(args.region)
    else:
        seed_tables(args.region)
