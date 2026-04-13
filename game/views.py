import json
import logging
import time
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .utils import (
    LETTER_STATUS_CORRECT,
    MAX_GUESSES,
    WORD_LENGTH,
    is_valid_guess,
    random_answer,
    score_guess,
    word_set,
)

SESSION_KEY = "wordle_game"
DEBUG_LOG_PATH = Path(settings.BASE_DIR) / ".cursor" / "debug-c16252.log"
_agent_logger = logging.getLogger("game.debug_agent")


def _debug_log(run_id: str, hypothesis_id: str, location: str, message: str, data: dict) -> None:
    payload = {
        "sessionId": "c16252",
        "runId": run_id,
        "hypothesisId": hypothesis_id,
        "location": location,
        "message": message,
        "data": data,
        "timestamp": int(time.time() * 1000),
    }
    # region agent log
    line = json.dumps(payload)
    _agent_logger.info(line)
    try:
        DEBUG_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with DEBUG_LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(line + "\n")
    except OSError:
        pass
    # endregion


def _build_empty_rows(guesses: list[str], feedback: list[list[str]]) -> list[list[dict[str, str]]]:
    rows: list[list[dict[str, str]]] = []

    for guess, statuses in zip(guesses, feedback):
        row = [{"letter": letter.upper(), "status": status} for letter, status in zip(guess, statuses)]
        rows.append(row)

    while len(rows) < MAX_GUESSES:
        rows.append([{"letter": "", "status": ""} for _ in range(WORD_LENGTH)])
    return rows


def _ensure_game(request) -> dict:
    state = request.session.get(SESSION_KEY)
    if state:
        # region agent log
        _debug_log(
            "post-fix",
            "H3",
            "game/views.py:_ensure_game",
            "Existing session state loaded",
            {
                "status": state.get("status"),
                "guessCount": len(state.get("guesses", [])),
            },
        )
        # endregion
        return state

    state = {
        "answer": random_answer(),
        "guesses": [],
        "feedback": [],
        "status": "playing",
    }
    request.session[SESSION_KEY] = state
    # region agent log
    _debug_log(
        "post-fix",
        "H3",
        "game/views.py:_ensure_game",
        "New session state created",
        {
            "status": state["status"],
            "guessCount": len(state["guesses"]),
            "answerLength": len(state["answer"]),
        },
    )
    # endregion
    return state


@require_GET
def index(request):
    state = _ensure_game(request)
    guesses = state["guesses"]
    feedback = state["feedback"]
    rows = _build_empty_rows(guesses, feedback)
    game_over = state["status"] in {"won", "lost"}

    context = {
        "rows": rows,
        "guess_count": len(guesses),
        "max_guesses": MAX_GUESSES,
        "word_length": WORD_LENGTH,
        "game_over": game_over,
        "status": state["status"],
    }
    return render(request, "game/index.html", context)


@require_POST
def submit_guess(request):
    state = _ensure_game(request)
    # region agent log
    raw_guess = request.POST.get("guess", "")
    normalized_guess = raw_guess.strip().lower()
    in_list = normalized_guess in word_set()
    _debug_log(
        "post-fix",
        "H1",
        "game/views.py:submit_guess:entry",
        "Submit guess request received",
        {
            "rawGuess": raw_guess,
            "normalizedGuess": normalized_guess,
            "length": len(normalized_guess),
            "isAlpha": normalized_guess.isalpha(),
            "inWordList": in_list,
            "status": state["status"],
            "guessCount": len(state["guesses"]),
        },
    )
    # endregion
    if state["status"] != "playing":
        # region agent log
        _debug_log(
            "post-fix",
            "H3",
            "game/views.py:submit_guess:status_guard",
            "Rejected guess because game is not in playing state",
            {"status": state["status"]},
        )
        # endregion
        return redirect("index")

    guess = normalized_guess
    if not is_valid_guess(guess):
        # region agent log
        _debug_log(
            "post-fix",
            "H2",
            "game/views.py:submit_guess:invalid_guess",
            "Guess failed validation",
            {
                "guess": guess,
                "length": len(guess),
                "isAlpha": guess.isalpha(),
                "inWordList": guess in word_set(),
            },
        )
        # endregion
        messages.error(request, "Not a recognized word.")
        return redirect("index")

    guesses = state["guesses"]
    feedback = state["feedback"]
    if len(guesses) >= MAX_GUESSES:
        # region agent log
        _debug_log(
            "post-fix",
            "H4",
            "game/views.py:submit_guess:max_guesses",
            "Rejected guess because max guesses reached",
            {"guessCount": len(guesses), "maxGuesses": MAX_GUESSES},
        )
        # endregion
        return redirect("index")

    result = score_guess(guess, state["answer"])
    guesses.append(guess)
    feedback.append(result)

    if all(status == LETTER_STATUS_CORRECT for status in result):
        state["status"] = "won"
        messages.success(request, "Nice! You guessed the word.")
    elif len(guesses) >= MAX_GUESSES:
        state["status"] = "lost"
        messages.error(request, f"Game over. The word was {state['answer'].upper()}.")

    request.session[SESSION_KEY] = state
    # region agent log
    _debug_log(
        "post-fix",
        "H5",
        "game/views.py:submit_guess:accepted",
        "Guess accepted and saved",
        {
            "guess": guess,
            "result": result,
            "newStatus": state["status"],
            "guessCount": len(guesses),
        },
    )
    # endregion
    return redirect("index")


@require_POST
def new_game(request):
    request.session[SESSION_KEY] = {
        "answer": random_answer(),
        "guesses": [],
        "feedback": [],
        "status": "playing",
    }
    messages.info(request, "New game started.")
    return redirect("index")
