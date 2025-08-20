import pytest
from util.ForChangeWifi import for_change_wifi


@pytest.fixture(scope="session", autouse=True)
def change_wifi():
    """
    切换工程连接的wifi为config，yaml中配置的wifi
    :return:
    """
    # wifi_status = for_change_wifi()
    wifi_status = "已手工预置"
    return wifi_status