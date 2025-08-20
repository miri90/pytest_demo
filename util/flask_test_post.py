import time
import requests
from util.logger_util import LoggerUtil

log = LoggerUtil()


def b_mock(url):
    header = {
        "Content-Type": "application/json"
    }
    data = {
        "agvCode": "111",
        "trafficId": "11",
        "uuid": "11sssf121d",
        "method": "apply",
        "reqCode": "124443",
        "AGVType": "AGVType"
    }
    p = requests.post(url=url, headers=header, json=data)
    log.info(p.text)

def a_mock(url):
    header = {
        "Content-Type": "application/json"
    }
    data = {
        "agvCode": "111",
        "trafficId": "11",
        "uuid": "11sssf121d",
        "method": "leave",
        "reqCode": "124443",
        "AGVType": "AGVType"
    }
    p = requests.post(url=url, headers=header, json=data)
    log.info(p.text)


if __name__ == '__main__':
    url_local = 'http://192.168.12.33:8182/notifyTrafficTask'
    for i in range(3 * 10):
        b_mock(url_local)
        if i % 2 == 0:
            a_mock(url_local)
        time.sleep(1)
