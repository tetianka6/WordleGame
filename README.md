# Django Wordle Game

A simple Wordle-style game built with Django, HTML/CSS, and JavaScript.

## Features

- 5-letter hidden word
- 6 guesses per game
- Random answer chosen from an answer list
- Guess validation against a larger allowed-words list
- Tile feedback (`correct`, `present`, `absent`)
- Session-based game state and "New Game" reset

## Tech Stack

- Backend: Django (Python)
- Frontend: Django templates, HTML, CSS, JavaScript
- Data: text word lists in `game/data/`

## Project Structure

```text
WordleGame/
├── config/
├── game/
│   ├── data/
│   ├── static/game/
│   ├── templates/game/
│   ├── utils.py
│   └── views.py
├── manage.py
└── requirements.txt
```

## Setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the development server:

   ```bash
   python manage.py runserver
   ```

4. Open the app:

   [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

## Run Tests

```bash
python manage.py test
```
