from datetime import date

from app.database import SessionLocal
from app.models import Base
from app.database import engine
from app.models.member import Member
from app.models.movie import Movie
from app.services.auth_service import hash_password
from app.services.family_service import create_family_with_unique_invite_code
from app.services.movie_service import get_or_create_tags


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Member).filter(Member.email == "demo@memoryflix.local").first():
            print("Demo data already exists.")
            return

        family = create_family_with_unique_invite_code(db, "Kim Family")
        db.add(family)
        db.flush()

        members = [
            Member(
                family_id=family.id,
                email="demo@memoryflix.local",
                password_hash=hash_password("password123!"),
                display_name="Soyeon",
                role="daughter",
                is_admin=True,
            ),
            Member(
                family_id=family.id,
                email="grandma@memoryflix.local",
                password_hash=hash_password("password123!"),
                display_name="Grandma",
                role="grandmother",
                birth_year=1948,
                large_text_mode=True,
            ),
        ]
        db.add_all(members)
        db.flush()

        categories = [
            "documentary",
            "laughter",
            "photo_gallery",
            "travel",
            "school",
            "documentary",
            "travel",
            "laughter",
            "photo_gallery",
            "school",
        ]
        for index in range(30):
            category = categories[index % len(categories)]
            movie = Movie(
                family_id=family.id,
                title=f"MemoryFlix Demo Movie {index + 1}",
                description="A warm family memory for frontend integration.",
                poster_url=f"https://picsum.photos/seed/memoryflix-{index}/600/900",
                video_url="https://example.com/demo.mp4",
                duration_sec=0 if category == "photo_gallery" else 180 + index,
                event_date=date(2025, (index % 12) + 1, (index % 27) + 1),
                location="Seoul",
                category=category,
                created_by=members[0].id,
            )
            movie.people = members
            movie.tags = get_or_create_tags(db, family.id, [category, "family"])
            db.add(movie)

        db.commit()
        print(f"Created demo family invite_code={family.invite_code}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
