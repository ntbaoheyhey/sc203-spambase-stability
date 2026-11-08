"""Offline mocked SDK boundary; no account or network imports."""
import types
import unittest
from unittest.mock import MagicMock
from second_model_quota_sdk import fetch_quota
from kagglesdk.kernels.types.kernels_api_service import ApiGetAcceleratorQuotaStatisticsRequest

class TestQuotaSDK(unittest.TestCase):
    def test_one_typed_sdk_request(self):
        response = object()
        endpoint = MagicMock(return_value=response)
        client = types.SimpleNamespace(kernels=types.SimpleNamespace(kernels_api_client=
            types.SimpleNamespace(get_accelerator_quota_statistics=endpoint)))
        context = MagicMock(); context.__enter__.return_value = client
        api = types.SimpleNamespace(build_kaggle_client=MagicMock(return_value=context))
        self.assertIs(fetch_quota(api),response)
        endpoint.assert_called_once()
        self.assertIsInstance(endpoint.call_args.args[0],ApiGetAcceleratorQuotaStatisticsRequest)

if __name__ == '__main__':unittest.main()
