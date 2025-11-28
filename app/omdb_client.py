from typing import Dict, Optional
import requests


def fetch_movie_by_title(title: str, api_key: str) -> Optional[Dict[str, str]]:
    """Fetch movie details from OMDb by exact title.

    Returns a subset of fields: Title, Year, imdbID, Poster, Plot, Genre.
    Raises on HTTP errors; returns None if not found.
    """
    url = "https://www.omdbapi.com/"
    params = {"t": title, "apikey": api_key}
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if not data or data.get("Response") == "False":
        return None
    return {
        "Title": data.get("Title"),
        "Year": data.get("Year"),
        "imdbID": data.get("imdbID"),
        "Poster": data.get("Poster"),
        "Plot": data.get("Plot"),
        "Genre": data.get("Genre"),
    }
