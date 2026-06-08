from sqlalchemy.orm import Session, selectinload

from app.models.member import Member
from app.models.movie import Movie
from app.models.movie_view import MovieView
from app.schemas.movie import HomeResponse, HomeSection
from app.services.movie_service import to_movie_summary, to_movie_summary_with_progress


HOME_SECTIONS: list[tuple[str, str, str | None, str | None]] = [
    ("today", "오늘의 상영관", "가족이 함께 많이 본 작품", None),
    ("by_season", "계절별 보기", "계절마다 다시 만나는 장면", None),
    ("memory_lane", "추억 영화관", "1년 전부터 오늘까지", None),
    ("siblings", "자매 이야기", None, None),
    ("documentary", "가족 다큐", "긴 호흡으로 이어지는 이야기", "documentary"),
    ("laughter", "웃음 개봉관", "다시 봐도 웃음 나는 순간", "laughter"),
    ("photo_gallery", "가족 사진관", "정지된 시간들의 갤러리", "photo_gallery"),
    ("travel", "여행 영화관", "함께 걸었던 길들", "travel"),
    ("school", "학교 이야기", "성장과 발자취", "school"),
]


def get_home_response(db: Session, member: Member) -> HomeResponse:
    sections: list[HomeSection] = []
    resume_items = _get_resume_section(db, member)
    if resume_items:
        sections.append(
            HomeSection(
                key="resume",
                title="이어보기",
                subtitle="보던 가족 영화를 계속 감상하세요",
                movies=resume_items,
            )
        )
    for key, title, subtitle, category in HOME_SECTIONS:
        query = (
            db.query(Movie)
            .options(selectinload(Movie.people), selectinload(Movie.tags))
            .filter(Movie.family_id == member.family_id)
        )
        if category is not None:
            query = query.filter(Movie.category == category)
        elif key == "photo_gallery":
            query = query.filter(Movie.duration_sec == 0)
        movies = query.order_by(Movie.created_at.desc()).limit(8).all()
        sections.append(
            HomeSection(
                key=key,
                title=title,
                subtitle=subtitle,
                movies=[to_movie_summary(db, movie, member.id) for movie in movies],
            )
        )
    return HomeResponse(sections=sections)


def _get_resume_section(db: Session, member: Member):
    rows = (
        db.query(MovieView)
        .join(Movie)
        .options(selectinload(MovieView.movie).selectinload(Movie.people), selectinload(MovieView.movie).selectinload(Movie.tags))
        .filter(MovieView.member_id == member.id, Movie.family_id == member.family_id, MovieView.completed.is_(False))
        .order_by(MovieView.viewed_at.desc(), MovieView.id.desc())
        .limit(24)
        .all()
    )
    seen_movie_ids: set[int] = set()
    items = []
    for view in rows:
        if view.movie_id in seen_movie_ids:
            continue
        seen_movie_ids.add(view.movie_id)
        items.append(to_movie_summary_with_progress(db, view.movie, member.id, view.watched_seconds))
        if len(items) >= 8:
            break
    return items
