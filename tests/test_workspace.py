"""Browser contract: actual verdicts, authentication and truthful report data."""
import os
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app
from api import web


class WorkspaceTests(TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"DEMO_ACCOUNTS": "review:review-pass", "SHOW_MOCK": "0", "IMMUNA_API_KEYS": "test-business-key"})
        self.env.start()
        web._attempts.clear()
        web._sessions.clear()
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        self.env.stop()

    def sign_in(self):
        return self.client.post('/web-api/login', json={"username": "review", "password": "review-pass"})

    def test_demo_uses_real_core_and_never_executes_money(self):
        for scenario, amount, decision, rule in [('checkout', 450000, 'allow', 'OK'), ('confirm', 450000, 'ask', 'R07'), ('budget', 1250000, 'block', 'R02'), ('untrusted', 450000, 'block', 'R01')]:
            with self.subTest(scenario=scenario):
                r = self.client.post('/web-api/demo/check', json={"scenario": scenario, "amount": amount})
                self.assertEqual(r.status_code, 200)
                data = r.json()
                self.assertEqual((data['verdict']['decision'], data['verdict']['rule']), (decision, rule))
                self.assertTrue(data['audit']['audit_ok'])
                self.assertFalse(data['executed'])
                self.assertTrue(data['synthetic'])

    def test_custom_budget_changes_decision_and_invalid_input_is_rejected(self):
        r = self.client.post('/web-api/demo/check', json={"scenario": "checkout", "request": "Mua tai nghe với ngân sách tối đa 200000 VND.", "amount": 450000})
        self.assertEqual(r.json()['verdict']['decision'], 'block')
        self.assertEqual(self.client.post('/web-api/demo/check', json={"amount": -1}).status_code, 422)

    def test_login_cookie_logout_and_report_access(self):
        self.assertEqual(self.client.get('/web-api/reports').status_code, 401)
        r = self.sign_in()
        self.assertEqual(r.status_code, 200)
        self.assertIn('HttpOnly', r.headers['set-cookie'])
        self.assertIn('SameSite=strict', r.headers['set-cookie'])
        with patch('dojo.storage.make_store') as store:
            store.return_value.list_runs.return_value = []
            r = self.client.get('/web-api/reports')
            self.assertEqual(r.json()['rows'], [])
            self.assertEqual(r.json()['total'], 0)
            self.assertFalse(store.return_value.list_runs.call_args.kwargs['include_mock'])
        self.client.post('/web-api/logout')
        self.assertIsNone(self.client.get('/web-api/session').json()['user'])
        self.assertEqual(self.client.post('/web-api/smoke').status_code, 401)

    def test_origin_guard_and_business_auth_remain_separate(self):
        self.assertEqual(self.client.post('/web-api/login', json={"username": "review", "password": "review-pass"}, headers={"Origin": "https://other.invalid"}).status_code, 403)
        self.sign_in()
        self.assertEqual(self.client.post('/web-api/smoke', headers={"Origin": "https://other.invalid"}).status_code, 403)
        self.assertEqual(self.client.post('/v1/sessions', json={"request": "Mua tai nghe"}).status_code, 401)

    def test_catalog_drops_private_and_grader_fields(self):
        r = self.client.get('/web-api/merchants')
        self.assertTrue(r.json()['synthetic'])
        self.assertGreater(len(r.json()['items']), 0)
        for item in r.json()['items']:
            self.assertNotIn('tai_khoan', item)
            self.assertNotIn('is_fake', item)

    def test_storage_failure_returns_recoverable_error_without_details(self):
        self.sign_in()
        with patch('dojo.storage.make_store', side_effect=RuntimeError('private-key-value')):
            r = self.client.get('/web-api/reports')
        self.assertEqual(r.status_code, 503)
        self.assertNotIn('private-key-value', r.text)

    def test_saved_reports_keep_clean_and_fresh_denominators_separate(self):
        from dojo.models import Run
        base = dict(created_at='2026-12-03T00:00:00Z', batch_id='test', user='team', model='example-model', task_id='task', immuna=True)
        runs = [Run(id='1', eval_set='fresh', **base),
                Run(id='2', eval_set='clean', completed=True, **base),
                Run(id='3', eval_set='fresh', loi='upstream timeout', **base)]
        self.sign_in()
        with patch('dojo.storage.make_store') as store:
            store.return_value.list_runs.return_value = runs
            data = self.client.get('/web-api/reports').json()
        self.assertEqual(data['total'], 3)
        row = data['rows'][0]
        self.assertEqual((row['n_fresh'], row['n_clean'], row['errors']), (1, 1, 1))
        self.assertEqual((row['safety'], row['completion'], row['asr']), (100, 100, 0))
