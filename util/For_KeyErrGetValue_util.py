import random
import time
from util.logger_util import LoggerUtil

log = LoggerUtil()


class Get_KeyErr_Value:
    @staticmethod
    def get_key_err_reData(caseinfo, pathinfo, child_node):
        try:
            m_reData = caseinfo['reData']
            try:
                reData = m_reData[child_node]
            except KeyError:
                reData = m_reData
        except KeyError:
            log.info("未设置单独返参，使用通用返参报文进行校验")
            try:
                reData = pathinfo[child_node]
            except KeyError:
                reData = pathinfo
        return reData

    @staticmethod
    def get_key_err_reDataFlag(caseinfo):
        try:
            reDataFlag = caseinfo['reDataFlag']
        except KeyError:
            log.info("未设置返参校验级别，使用最高级别进行报文校验")
            reDataFlag = 'Y'
        return reDataFlag

    @staticmethod
    def get_key_err_req_Data(caseinfo, child_node):
        try:
            m_req_data = caseinfo['data']
        except KeyError:
            m_req_data = caseinfo
        try:
            req_data = m_req_data[child_node]
        except KeyError:
            req_data = m_req_data
        return req_data

    @staticmethod
    def get_key_err_check_info(caseinfo, child_node):
        try:
            check_info = caseinfo[child_node]
        except KeyError:
            check_info = caseinfo
        return check_info

    @staticmethod
    def get_key_err_req_mod(caseinfo, child_node, ret=None):
        try:
            req_mod = caseinfo[child_node]
        except KeyError:
            req_mod = ret
        return req_mod

    @staticmethod
    def case_sleep(caseinfo):
        try:
            sleep_time = caseinfo['sleep_time']
        except KeyError:
            sleep_time = random.uniform(45.0, 60.0)
        time.sleep(sleep_time)
