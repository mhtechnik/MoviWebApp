# MoviWeb

Eine kleine Flask-App zum Verwalten von Nutzern und deren Lieblingsfilmen.

## Setup
1. Python 3.11+ installieren und venv aktivieren.
2. Abhängigkeiten installieren: `pip install -r requirements.txt`
3. (Optional) OMDb-API-Key setzen: `set OMDB_API_KEY=dein_key`
4. App starten: `python app.py`

Standardmäßig wird eine SQLite-DB `moviweb.db` im Projektverzeichnis angelegt.

## Wichtige Routen
- `GET /` – Startseite mit Nutzer-Anlegen-Formular.
- `POST /users` – Nutzer anlegen, leitet auf dessen Filmseite.
- `GET /users` – Nutzerübersicht mit Links zu den jeweiligen Filmen.
- `GET /users/<user_id>/movies` – Filme eines Nutzers anzeigen und neue hinzufügen.
- `POST /users/<user_id>/movies` – Film anlegen (holt optional OMDb-Daten, wenn `OMDB_API_KEY` gesetzt ist).
- `POST /users/<user_id>/movies/<movie_id>/update` – Film aktualisieren (Titel, Jahr, Rating, IMDB, Poster, Plot).
- `POST /users/<user_id>/movies/<movie_id>/delete` – Film löschen.
- `POST /users/<user_id>/delete` – Nutzer samt Filmen löschen.

## Fehlerbehandlung
- 404/500 haben eigene Templates; unerwartete Ausnahmen werden geloggt und als 500 gerendert.
- Flash-Meldungen informieren bei Fehlern (z.B. doppelter Nutzername).
- Setze `SECRET_KEY`, um Sessions/Flash abzusichern (fällt sonst auf `dev-secret-key` zurück).

## Styling
- Dark-Theme in `static/style.css` mit Kartenlayout, Hero-Bereich und Buttons.
- Templates liegen unter `templates/` (u.a. `index.html`, `list_users.html`, `movies.html`, `edit_movie.html`).

## Notizen
- Datenschema in `models.py`; Datenzugriff via `data_manager.py`.
- OMDb-Client unter `app/omdb_client.py` (optional).
