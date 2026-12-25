#!/usr/bin/python3
import unittest
from unittest.mock import Mock, patch

import Webhook


class FarazSmsTests(unittest.TestCase):
    def test_farazsms_posts_simple_sms_payload(self):
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'success',
            'message': '',
            'data': {'id': 1, 'type': 'simple', 'status': 'in-queue'},
        }
        mock_response.raise_for_status.return_value = None

        with patch(
            'Webhook.requests.post', return_value=mock_response
        ) as mock_post:
            result = Webhook.farazsms('critical-firing : node down')

        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertEqual(
            args[0], 'https://api.farazsms.com/ws/v1/sms/simple'
        )
        self.assertEqual(
            kwargs['headers']['Api-Key'], 'YOUR FARAZ SMS API KEY'
        )
        self.assertEqual(
            kwargs['headers']['Content-Type'], 'application/json'
        )
        self.assertEqual(kwargs['headers']['Accept'], 'application/json')
        self.assertEqual(kwargs['json'], {
            'text': 'critical-firing : node down',
            'recipients': ['YOUR NUMBER'],
            'line_number': 'YOUR FARAZ SMS LINE NUMBER',
            'number_format': 'english',
        })
        self.assertEqual(result['status'], 'success')

    def test_farazsms_prints_http_error(self):
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = (
            Webhook.requests.exceptions.HTTPError('401 Client Error')
        )

        with patch('Webhook.requests.post', return_value=mock_response):
            with patch('builtins.print') as mock_print:
                result = Webhook.farazsms('critical-firing : node down')

        self.assertIsNone(result)
        mock_print.assert_called_once()

    def test_farazsms_prints_request_exception(self):
        with patch(
            'Webhook.requests.post',
            side_effect=Webhook.requests.exceptions.RequestException(
                'connection failed'
            ),
        ):
            with patch('builtins.print') as mock_print:
                result = Webhook.farazsms('critical-firing : node down')

        self.assertIsNone(result)
        mock_print.assert_called_once()

    def test_sms_uses_farazsms_when_selected(self):
        with patch.object(Webhook, 'sms_provider', 'farazsms'):
            with patch.object(
                Webhook, 'farazsms', return_value={'status': 'success'}
            ) as mock_faraz:
                with patch.object(Webhook, 'kavenegar_sms') as mock_kavenegar:
                    result = Webhook.sms('alert')

        mock_faraz.assert_called_once_with('alert')
        mock_kavenegar.assert_not_called()
        self.assertEqual(result['status'], 'success')

    def test_sms_uses_kavenegar_by_default(self):
        with patch.object(
            Webhook, 'kavenegar_sms', return_value=['ok']
        ) as mock_kavenegar:
            with patch.object(Webhook, 'farazsms') as mock_faraz:
                result = Webhook.sms('alert')

        mock_kavenegar.assert_called_once_with('alert')
        mock_faraz.assert_not_called()
        self.assertEqual(result, ['ok'])


if __name__ == '__main__':
    unittest.main()
