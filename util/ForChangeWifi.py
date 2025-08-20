import pywifi
from pywifi import const
import time
from util.yaml_util import read_config_yaml
from util.logger_util import LoggerUtil

log = LoggerUtil()


"""
自动清除当前wifi连接，将第一个网络适配器的wifi连接替换为指定的wifi网络
"""

def for_change_wifi(new_ssid=None, new_psw=None):
    if new_ssid is None:
        wifi_info = read_config_yaml(read_config_yaml("env"), "wifi_config")
        new_ssid = wifi_info['name']
        new_psw = wifi_info['psw']
        # log.debug(new_ssid)
        # log.debug(new_psw)
    # 创建一个WiFi驱动接口
    interface = pywifi.PyWiFi()

    # 选择一个网络适配器
    adapter = interface.interfaces()[0]

    # 断开所有已连接的WiFi
    adapter.disconnect()

    # 创建WiFi连接文件
    profile = pywifi.Profile()
    profile.ssid = new_ssid  # 将这里改为你要连接的WiFi名称
    profile.auth = const.AUTH_ALG_OPEN  # 选择WiFi加密算法
    profile.akm.append(const.AKM_TYPE_WPA2PSK)  # 选择认证密钥管理方式
    profile.cipher = const.CIPHER_TYPE_CCMP  # 选择加密单元
    profile.key = new_psw  # 将这里改为你要连接的WiFi密码

    # 删除旧的配置文件
    adapter.remove_all_network_profiles()

    # 获取接口信息
    adapter.status()

    # 设定新的配置文件
    new_profile = adapter.add_network_profile(profile)

    # 连接到指定的WiFi
    adapter.connect(new_profile)

    # 检查是否连接成功
    break_num = 0
    while adapter.status() != const.IFACE_CONNECTED:
        break_num += 1
        log.debug(f"已连接尝试{break_num}秒！")
        time.sleep(1)
        if break_num >= 30:
            break

    # 返回连接状态，4为连接成功
    if adapter.status() == 4:
        log.info("wifi连接成功")
        time.sleep(3)
    else:
        log.error("wifi连接异常")
    return adapter.status()

if __name__ == '__main__':
    ssid_12 = "200123DC"  # 810机型12号机器所用wifi,5楼
    ssid_13 = "200129D1"  # 810机型132号机器所用wifi,-1楼
    ssid_E2 = "***E2"  # 810机型E2号机器所用wifi,-1楼
    ssid_50 = "" # 50机型？号机器wifi名称
    ssid_5g = "xiazhiTech-5G" # 办公室5G网络所用wifi
    passwd = "xzkjxzkj"  # WiFi密码
    ssid = ssid_12
    # wifi_status = for_change_wifi(ssid, passwd)
    wifi_status = for_change_wifi()
    log.info(f"wifi {ssid} 返回的连接状态为：{wifi_status}")
