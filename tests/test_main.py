import unittest
import json
import unittest
import json
from src.main import app

class TestWebhook(unittest.TestCase):

    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_webhook_failed_build(self):
        # Sample payload for a failed build
        failed_build_payload = {
            "eventType": "build.complete",
            "resource": {
                "id": 123,
                "buildNumber": "20251114.1",
                "status": "failed",
                "result": "failed",
                "queueTime": "2025-11-14T10:00:00Z",
                "startTime": "2025-11-14T10:01:00Z",
                "finishTime": "2025-11-14T10:05:00Z",
                "project": {
                    "name": "MyAwesomeProject"
                },
                "definition": {
                    "name": "MyAwesomeProject-CI"
                },
                "requestedFor": {
                    "displayName": "John Doe"
                }
            }
        }
        
        response = self.app.post('/webhook',
                                 data=json.dumps(failed_build_payload),
                                 content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.get_data(as_text=True))
        self.assertEqual(response_data['status'], 'success')

    def test_webhook_other_event(self):
        # Sample payload for a different event
        other_event_payload = {
            "eventType": "git.push",
            "resource": {}
        }

        response = self.app.post('/webhook',
                                 data=json.dumps(other_event_payload),
                                 content_type='application/json')

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.get_data(as_text=True))
        self.assertEqual(response_data['status'], 'ignored')

    def test_webhook_unsupported_method(self):
        response = self.app.get('/webhook')
        self.assertEqual(response.status_code, 405)

if __name__ == '__main__':
    unittest.main()
