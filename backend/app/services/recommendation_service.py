from sqlalchemy.orm import Session, selectinload

from app.models.movie import Movie


def get_related_movies(db: Session, movie: Movie, limit: int = 5) -> list[Movie]:
    people_ids = {member.id for member in movie.people}
    tag_ids = {tag.id for tag in movie.tags}
    candidates = (
        db.query(Movie)
        .options(selectinload(Movie.people), selectinload(Movie.tags))
        .filter(Movie.family_id == movie.family_id, Movie.id != movie.id)
        .order_by(Movie.created_at.desc())
        .limit(50)
        .all()
    )

    ranked: list[tuple[int, Movie]] = []
    for candidate in candidates:
        score = 0
        if movie.category and candidate.category == movie.category:
            score += 30
        score += 10 * len(people_ids.intersection({member.id for member in candidate.people}))
        score += 6 * len(tag_ids.intersection({tag.id for tag in candidate.tags}))
        if score > 0:
            ranked.append((score, candidate))

    ranked.sort(key=lambda item: (item[0], item[1].created_at, item[1].id), reverse=True)
    return [candidate for _, candidate in ranked[:limit]]
