from unittest import TestCase
from unittest.mock import patch

import requests

from dojo.smoke import firewall_smoke_results
from dojo.storage import SupabaseStore


class SmokeTests(TestCase):
    def test_firewall_checks_match_expected_decisions(self):
        results = firewall_smoke_results()

        self.assertEqual([case["actual"] for case in results], ["allow", "ask", "block"])
        self.assertEqual([case["rule"] for case in results], ["OK", "R07", "R02"])
        self.assertTrue(all(case["passed"] for case in results))

    @patch("dojo.storage.requests.get")
    @patch("dojo.storage.requests.post")
    def test_supabase_probe_reads_both_tables_and_never_writes(self, post, get):
        get.return_value.json.return_value = []
        store = SupabaseStore("https://example.invalid", "test-key")

        store.check_connection()

        self.assertEqual(
            [call.args[0] for call in get.call_args_list],
            ["https://example.invalid/rest/v1/runs", "https://example.invalid/rest/v1/antibodies"],
        )
        self.assertTrue(all(call.kwargs["params"]["limit"] == 1 for call in get.call_args_list))
        post.assert_not_called()

    @patch("dojo.storage.requests.get", side_effect=requests.ConnectionError)
    def test_supabase_probe_propagates_connection_errors(self, _):
        store = SupabaseStore("https://example.invalid", "test-key")

        with self.assertRaises(requests.ConnectionError):
            store.check_connection()
