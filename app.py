import os
from typing import Optional

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from werkzeug.exceptions import HTTPException

from data_manager import DataManager
from models import Movie, User, db
from app.omdb_client import fetch_movie_by_title

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///moviweb.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")

db.init_app(app)
data_manager = DataManager()


def _to_int(value: Optional[str]) -> Optional[int]:
    try:
        return int(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


@app.route("/")
def index():
    users = data_manager.get_users()
    return render_template("index.html", users=users)


@app.route("/users")
def list_users():
    users = data_manager.get_users()
    return render_template("list_users.html", users=users)


@app.route("/users", methods=["POST"])
def create_user():
    username = request.form.get("username")
    if not username:
        abort(400, "username is required")
    existing = User.query.filter_by(username=username).first()
    if existing:
        flash("Der Nutzername ist bereits vergeben.", "error")
        return redirect(url_for("index"))
    user = data_manager.create_user(username=username)
    return redirect(url_for("list_movies", user_id=user.id))


@app.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id: int):
    deleted = data_manager.delete_user(user_id)
    if not deleted:
        abort(404, "user not found")
    return redirect(url_for("index"))


@app.route("/users/<int:user_id>/movies", methods=["GET"])
def list_movies(user_id: int):
    user = User.query.get(user_id)
    if not user:
        abort(404, "user not found")
    movies = data_manager.get_movies(user_id)
    return render_template("movies.html", user=user, movies=movies)


@app.route("/users/<int:user_id>/movies/<int:movie_id>/edit", methods=["GET"])
def edit_movie(user_id: int, movie_id: int):
    user = User.query.get(user_id)
    if not user:
        abort(404, "user not found")
    movie = Movie.query.filter_by(id=movie_id, user_id=user.id).first()
    if not movie:
        abort(404, "movie not found")
    return render_template("edit_movie.html", user=user, movie=movie)


@app.route("/users/<int:user_id>/movies", methods=["POST"])
def add_movie(user_id: int):
    user = User.query.get(user_id)
    if not user:
        abort(404, "user not found")
    title = request.form.get("title")
    if not title:
        abort(400, "title is required")

    
    api_key = os.getenv("OMDB_API_KEY")
    omdb_data = None
    if api_key:
        try:
            omdb_data = fetch_movie_by_title(title, api_key)
            app.logger.info("OMDb lookup success for '%s': %s", title, omdb_data)
        except Exception as exc:
            app.logger.exception("OMDb lookup failed for '%s': %s", title, exc)
            omdb_data = None
    else:
        app.logger.info("No OMDB_API_KEY set; skipping OMDb lookup for '%s'", title)

    year = request.form.get("year") or (omdb_data.get("Year") if omdb_data else None)
    genre = request.form.get("genre") or (omdb_data.get("Genre") if omdb_data else None)
    rating = request.form.get("rating") or None
    rating_val = float(rating) if rating not in (None, "") else None

    movie = Movie(
        user_id=user.id,
        title=omdb_data.get("Title") if omdb_data and omdb_data.get("Title") else title,
        year=_to_int(year),
        genre=genre,
        rating=rating_val,
        imdb_id=omdb_data.get("imdbID") if omdb_data else None,
        poster=omdb_data.get("Poster") if omdb_data else None,
        plot=omdb_data.get("Plot") if omdb_data else None,
    )
    data_manager.add_movie(movie)
    return redirect(url_for("list_movies", user_id=user.id))


@app.route("/users/<int:user_id>/movies/<int:movie_id>/update", methods=["POST"])
def update_movie(user_id: int, movie_id: int):
    movie = Movie.query.filter_by(id=movie_id, user_id=user_id).first()
    if not movie:
        abort(404, "movie not found")

    updates = {}

    
    title = request.form.get("title")
    if title is not None and title != "":
        updates["title"] = title

    
    year_raw = request.form.get("year")
    if year_raw is not None:
        updates["year"] = _to_int(year_raw)

    
    rating_raw = request.form.get("rating")
    if rating_raw not in (None, ""):
        try:
            updates["rating"] = float(rating_raw)
        except (TypeError, ValueError):
            abort(400, "rating must be a number")

    imdb_id = request.form.get("imdb_id")
    if imdb_id is not None:
        updates["imdb_id"] = imdb_id or None

    poster = request.form.get("poster")
    if poster is not None:
        updates["poster"] = poster or None

    plot = request.form.get("plot")
    if plot is not None:
        updates["plot"] = plot or None

    if not updates:
        abort(400, "no fields to update")

    data_manager.update_movie(movie_id, **updates)
    return redirect(url_for("list_movies", user_id=user_id))


@app.route("/users/<int:user_id>/movies/<int:movie_id>/delete", methods=["POST"])
def delete_movie(user_id: int, movie_id: int):
    deleted = data_manager.delete_movie(movie_id)
    if not deleted:
        abort(404, "movie not found")
    return redirect(url_for("list_movies", user_id=user_id))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html", error=error), 404


@app.errorhandler(500)
def internal_error(error):
    app.logger.exception("Internal server error: %s", error)
    return render_template("500.html", error=error), 500


@app.errorhandler(Exception)
def unhandled_exception(error):
    if isinstance(error, HTTPException):
        return error
    app.logger.exception("Unhandled exception", exc_info=error)
    return render_template("500.html", error=error), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    host = os.getenv("FLASK_RUN_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_RUN_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "True").lower() in ("1", "true", "yes", "on")
    app.run(host=host, port=port, debug=debug)
