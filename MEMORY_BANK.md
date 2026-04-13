## Core Architecture

The game was built with Python and Django templates.

## Game Flow

- A hidden 5-letter word is selected for each game.
- The player gets up to 6 guesses.
- Each guess is validated against the allowed word list.
- Feedback is returned as `correct`, `present`, or `absent`.
- Game state is stored in session and can be reset with New Game.

## URL Routes

- `/` -> `index` view
- `/guess/` -> `submit_guess` view
- `/new-game/` -> `new_game` view

## App Structure

- `config/` contains project-level Django configuration.
- `game/` is the main app for gameplay logic.
- `game/data/` stores answer and allowed-word text files.
- `game/templates/game/` contains Django template files.
- `game/static/game/` contains CSS/JS assets.
- `game/utils.py` and `game/views.py` implement game logic and request handling.

## Future Improvements

- Add difficulty modes (different word lengths or attempts).
- Track player statistics (wins, streaks, average guesses).
- Improve UI feedback and animations for tiles/keyboard.
- Add daily challenge mode with date-based seeded words.
- Expand automated tests for edge cases and session behavior.
