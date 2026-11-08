"""SDK quota call without relying on the removed Kaggle CLI quota_view method."""
def fetch_quota(api):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetAcceleratorQuotaStatisticsRequest
    with api.build_kaggle_client() as client:
        return client.kernels.kernels_api_client.get_accelerator_quota_statistics(
            ApiGetAcceleratorQuotaStatisticsRequest())
