import unittest
from word_guess import mask_word, remaining_letters, compute_score

class TestLogic(unittest.TestCase):
    def test_mask_and_remaining(self):
        # mask_word checks
        self.assertEqual(mask_word("apple", ["a"]), "a _ _ _ _")
        self.assertEqual(mask_word("banana", ["b","a","n"]), "b a n a n a")
        # remaining_letters counts UNIQUE letters still unguessed
        # apple has unique letters: a, p, l, e  -> 4 total; with 'a' guessed -> remaining = 3 (p,l,e)
        self.assertEqual(remaining_letters("apple", ["a"]), 3)
        self.assertEqual(remaining_letters("apple", ["a","p","l","e"]), 0)

    def test_score_nonnegative(self):
        score = compute_score("python", attempts=3, lives_left=2, hints_used=0, wrong_whole=0)
        self.assertIsInstance(score, int)
        self.assertGreaterEqual(score, 0)

if __name__ == "__main__":
    unittest.main()
