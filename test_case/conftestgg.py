import pytest
from util.ForChangeWifi import for_change_wifi
from util.ForSftpDownload import download_folder_via_sftp


@pytest.fixture(scope="session", autouse=True)
def change_wifi():
    """
    切换工程连接的wifi为config，yaml中配置的wifi
    :return:
    """
    # wifi_status = for_change_wifi()
    wifi_status = "已手工预置"
    return wifi_status





@pytest.fixture(scope="session", autouse=True)
def get_sqlite3():
    db_status = download_folder_via_sftp(force_flag=False)
    return db_status