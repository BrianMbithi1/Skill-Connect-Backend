from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings

from app.models import Category, PriceUnit, ProviderProfile, Service, User, UserRole

CATEGORIES = [
    {"name": "Mechanic", "slug": "mechanic", "icon": "tyre"},
    {"name": "Plumbing", "slug": "plumbing", "icon": "pipe"},
    {"name": "Electrical", "slug": "electrical", "icon": "plug"},
]

# (owner name, email, profile, [(category slug, service name, price, unit, description)])
DEMO_PROVIDERS = [
    (
        "Juma Mwangi",
        "juma@demo.skillconnect",
        {"business_name": "Juma Plumbing Works", "town": "Westlands", "years_experience": 8,
         "bio": "Licensed plumber serving Westlands and Parklands. Same-day call-outs.",
         "rating_avg": 4.8, "rating_count": 63},
        [
            ("plumbing", "Unclog drain or toilet", 1500, PriceUnit.fixed, "Blocked sinks, showers and toilets."),
            ("plumbing", "Water heater repair", 800, PriceUnit.hourly, "Electric and gas water heaters."),
            ("plumbing", "Pipe installation", 3000, PriceUnit.fixed, "New pipes for kitchens and bathrooms."),
        ],
    ),
    (
        "Peter Otieno",
        "otieno@demo.skillconnect",
        {"business_name": "Otieno Auto Rescue", "town": "Thika Road", "years_experience": 11,
         "bio": "24/7 roadside help across Nairobi: batteries, tyres, towing.",
         "rating_avg": 4.6, "rating_count": 41},
        [
            ("mechanic", "Jump start", 1000, PriceUnit.fixed, "Flat battery? We come to you."),
            ("mechanic", "Flat tyre change", 800, PriceUnit.fixed, "Spare fitted or puncture repaired."),
            ("mechanic", "Towing (within Nairobi)", 6000, PriceUnit.fixed, "Tow to the garage of your choice."),
            ("mechanic", "Engine diagnostics", 2500, PriceUnit.fixed, "Computer scan and written report."),
        ],
    ),
    (
        "Grace Wanjiku",
        "wanjiku@demo.skillconnect",
        {"business_name": "Wanjiku Electricals", "town": "Kilimani", "years_experience": 6,
         "bio": "Certified electrician for homes and small shops.",
         "rating_avg": 4.7, "rating_count": 28},
        [
            ("electrical", "Power outage / tripping breaker", 1500, PriceUnit.fixed, "Find and fix the fault."),
            ("electrical", "Socket and light installation", 700, PriceUnit.hourly, "New sockets, switches and lights."),
            ("electrical", "House rewiring", 2000, PriceUnit.hourly, "Full or partial rewiring."),
        ],
    ),
    (
        "Ali Faraji",
        "faraji@demo.skillconnect",
        {"business_name": "Faraji Plumbers", "town": "Embakasi", "years_experience": 4,
         "bio": "Affordable plumbing in Embakasi and South B.",
         "rating_avg": 4.3, "rating_count": 12},
        [
            ("plumbing", "Fix leaking pipe", 1200, PriceUnit.fixed, "Leaks under sinks and in walls."),
            ("plumbing", "Unclog drain or toilet", 1300, PriceUnit.fixed, "Fast unblocking with proper tools."),
        ],
    ),
]


def seed_categories(db: Session) -> None:
    existing = set(db.scalars(select(Category.slug)))
    db.add_all(Category(**c) for c in CATEGORIES if c["slug"] not in existing)
    db.commit()


def seed_demo_providers(db: Session) -> None:
    if db.scalar(select(ProviderProfile.id).limit(1)) is not None:
        return  # there are already providers; never add demo data on top of real data
    categories = {c.slug: c for c in db.scalars(select(Category))}
    for full_name, email, profile_data, services in DEMO_PROVIDERS:
        user = User(email=email, full_name=full_name, role=UserRole.provider)
        profile = ProviderProfile(user=user, is_verified=True, **profile_data)
        profile.services = [
            Service(category=categories[slug], name=name, price=price, price_unit=unit, description=desc)
            for slug, name, price, unit, desc in services
        ]
        db.add(profile)
    db.commit()


def run_seed(db: Session) -> None:
    """Called by app/main.py on startup."""
    seed_categories(db)
    if settings.seed_demo_data:
        seed_demo_providers(db)