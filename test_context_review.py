import unittest

from run_context_review import turn_usage


class TurnUsageTest(unittest.TestCase):
    def test_counts_only_new_turn_including_cached_input_once(self):
        def usage(inp, cached, out):
            return {"input_tokens": inp, "cached_input_tokens": cached, "output_tokens": out}
        def record(response, single, turn):
            return {"type": "token_usage_record", "payload": {"root_turn_id": "review", "response_id": response,
                    "usage": single, "turn_token_usage": turn, "thread_token_usage": usage(900, 600, 30)}}
        events = [record("a", usage(30, 20, 5), usage(30, 20, 5)),
                  record("b", usage(40, 25, 6), usage(70, 45, 11))]
        self.assertEqual(turn_usage(events), {"n_input_tokens": 70, "n_cache_tokens": 45, "n_output_tokens": 11})
        with self.assertRaisesRegex(ValueError, "Duplicate response"):
            turn_usage(events + [events[-1]])
