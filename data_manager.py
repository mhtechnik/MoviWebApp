from __future__ import annotations

from typing import Iterable, Optional

from models import Movie, User, db


class DataManager:
    """Simple ORM-based CRUD helper for Users and Movies."""

    def __init__(self, session=None) -> None:
        self.session = session or db.session

    
    def create_user(self, username: str) -> User:
        """Create and persist a new user."""
        user = User(username=username)
        self.session.add(user)
        self.session.commit()
        return user

    def get_users(self) -> Iterable[User]:
        """Return all users ordered by username."""
        return User.query.order_by(User.username.asc()).all()

    
    def get_movies(self, user_id: int) -> Iterable[Movie]:
        """Return all movies for a given user ordered by newest id first."""
        return Movie.query.filter_by(user_id=user_id).order_by(Movie.id.desc()).all()

    def add_movie(
        self,
        movie: Movie,
    ) -> Movie:
        """
        Persist a new Movie instance. Expect the Movie object to already have user_id set.
        """
        self.session.add(movie)
        self.session.commit()
        return movie

    def update_movie(self, movie_id: int, new_title: Optional[str] = None, **fields) -> Optional[Movie]:
        """
        Update a movie's fields. Returns the updated movie or None if not found.
        
        """
        movie = Movie.query.get(movie_id)
        if not movie:
            return None

        if new_title is not None:
            movie.title = new_title

        for key, value in fields.items():
            if hasattr(movie, key):
                setattr(movie, key, value)

        self.session.commit()
        return movie

    def delete_movie(self, movie_id: int) -> bool:
        """Delete a movie by id. Returns True if deleted, False if not found."""
        movie = Movie.query.get(movie_id)
        if not movie:
            return False
        self.session.delete(movie)
        self.session.commit()
        return True

    def delete_user(self, user_id: int) -> bool:
        """Delete a user. Returns True if deleted, False if not found."""
        user = User.query.get(user_id)
        if not user:
            return False
        self.session.delete(user)
        self.session.commit()
        return True
