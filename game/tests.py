from django.test import Client, TestCase
from django.urls import reverse

from .utils import (
    LETTER_STATUS_ABSENT,
    LETTER_STATUS_CORRECT,
    LETTER_STATUS_PRESENT,
    is_valid_guess,
    score_guess,
)
from .views import SESSION_KEY


class ScoringTests(TestCase):
    def test_marks_correct_letters(self):
        result = score_guess("crane", "crane")
        self.assertEqual(result, [LETTER_STATUS_CORRECT] * 5)

    def test_handles_duplicate_letters(self):
        result = score_guess("allay", "apple")
        self.assertEqual(
            result,
            [
                LETTER_STATUS_CORRECT,
                LETTER_STATUS_PRESENT,
                LETTER_STATUS_ABSENT,
                LETTER_STATUS_ABSENT,
                LETTER_STATUS_ABSENT,
            ],
        )


class ValidationTests(TestCase):
    def test_common_word_allowed_even_if_not_in_answer_pool(self):
        self.assertTrue(is_valid_guess("hello"))


class GameplayTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_new_game_page_loads(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)

    def test_submitting_guess_updates_session(self):
        session = self.client.session
        session[SESSION_KEY] = {
            "answer": "apple",
            "guesses": [],
            "feedback": [],
            "status": "playing",
        }
        session.save()

        response = self.client.post(reverse("submit_guess"), {"guess": "apple"})
        self.assertEqual(response.status_code, 302)

        updated_session = self.client.session[SESSION_KEY]
        self.assertEqual(updated_session["status"], "won")
        self.assertEqual(updated_session["guesses"], ["apple"])
