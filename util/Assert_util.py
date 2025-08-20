import decimal
import json
import math
import allure
import pytest
import re
# from pytest_assume.plugin import assume
from datetime import datetime
from json import JSONDecodeError
from util.yaml_util import read_config_yaml
from util.for_compare_util import for_compare_util
from util.read_sql_util import read_sql_file
from util.analy_json import get_json_node_value, get_json_node_value_list
from util.ForCompareFormat_util import check_compare_format
from util.ForRunShell import SSH_Shell
from util.logger_util import LoggerUtil

log = LoggerUtil()


# 正常和异常业务检查
# 异常业务检查
def check_res_unit(check_info, res, title, path_name):
    if len(check_info) > 0:
        try:
            for assert_type, value in check_info.items():
                check_res_unit_ex(res, assert_type, value, title, path_name)
        except AttributeError:
            log.error(f"该用例{title}设置断言内容格式不正确，请修正")
            assert False, f"该用例{title}设置断言内容格式不正确，请修正"
    else:
        log.error(f"该用例{title}没有设置断言内容")
        assert False, f"该用例{title}没有设置断言内容"

def check_res_unit_ex(res, assert_type, value, title, path_name, which_one=0):
    if value is None:
        assert False, f"用例{title}进行{assert_type}校验时设置的值是空，请设置有效的校验项或者直接删除该校验项配置"

    try:
        new_res = json.loads(res.text)
    except JSONDecodeError:
        log.error(f"用例{title}，返回报文不是标准json，请检查，返参如下{res}")
        assert False, f"用例{title}，返回报文不是标准json，请检查，返参如下{res}"

    for msg, data in value.items():
        yq, sj_v = data[0], data[1]
        if isinstance(sj_v, str) and len(sj_v.split(".")) > 1:
            sj = sj_v.split(".")[0]
            sj_num = int(sj_v.split(".")[1])
        else:
            sj = sj_v
            sj_num = 0
        if assert_type == "equals":
            sj_value = get_json_node_value(new_res, sj, [])
            with allure.step(msg):
                if len(sj_value) == 0:
                    assert False, f"{title}进行{assert_type}校验时{sj}未获得有效返回值，请检查！"
                elif len(sj_value) > 0 and isinstance(sj_value[which_one], float):
                    assert yq == pytest.approx(
                        sj_value[sj_num]), f"用例{title}期望值等于：{yq}，实际返回值：{sj_value}"
                elif len(sj_value) > 0 and isinstance(yq, list):
                    assert list_equals(yq, sj_value), f"用例{title}期望值等于：{yq}，实际返回值：{sj_value}"
                else:
                    assert yq == sj_value[sj_num], f"用例{title}期望值等于：{yq}，实际返回值：{sj_value}"
        elif assert_type == "contains":
            sj_value = get_json_node_value(new_res, sj, [])
            with allure.step(msg):
                if len(sj_value) == 0:
                    assert False, f"{title},进行{assert_type}校验时{sj}未获得有效返回值，请检查！"
                else:
                    assert if_req_contains_part(yq, sj_value), f"用例{title}期望值包含：{yq}，实际返回值：{sj_value}"
        elif assert_type == "comparison":
            sj_value = get_json_node_value(new_res, sj, [])
            with allure.step(msg):
                if len(sj_value) == 0:
                    assert False, f"{title},进行{assert_type}校验时{sj}未获得有效返回值，请检查！"
                else:
                    operator = data[2]
                    sql_file_info = r'check_sql.*\.sql$'
                    if re.match(sql_file_info, yq):
                        sql, db_info = read_sql_file(path_name, yq)
                        if sql == "":
                            check_yq = f"{yq}没有有效的sql语句，请检查"
                        else:
                            check_yq = SSH_Shell().ssh_sql(sql)
                            log.info(f"对应节点原始返参为：{sj_value}")
                            log.info(f"数据库返回参数为：{check_yq}")
                    else:
                        check_yq = yq
                    assert for_compare_util(check_yq, sj_value,
                                            operator) is True, f"用例{title},期望：{yq} {operator} 实际返回值：{sj_value}"
        elif assert_type == "sql_check":
            sj_value = get_json_node_value_list(new_res, sj, [])
            sql_file_info = r'check_sql.*\.sql$'
            if re.match(sql_file_info, yq):
                sql, db_info = read_sql_file(path_name, yq)
                if sql == "":
                    with allure.step(msg):
                        assert False, f"{yq}中没有有效的sql语句，请检查"
                else:
                    sql_re_values = SSH_Shell().ssh_sql(sql)
            else:
                sql = yq
                sql_re_values = SSH_Shell().ssh_sql(sql)
            log.info(f"对应节点原始返参为：{sj_value}")
            log.info(f"数据库返回数据为：{sql_re_values}")
            compare_flag = compare_sql_req(sql_re_values, sj_value)
            with allure.step(msg):
                # 以数据库为基准输入进行比较，数据库数据要<=接口返参
                assert "success" == compare_flag, compare_flag


# 通用检查
def check_res_universal(caseinfo, pathinfo, res, title):
    check_info = read_config_yaml(read_config_yaml("env"), 'check_info')
    total_seconds = read_config_yaml(read_config_yaml("env"), 'total_seconds')
    try:
        reData = caseinfo['reData']
    except KeyError:
        log.info("未设置单独返参，使用通用返参报文进行校验")
        reData = pathinfo['reData']
    try:
        reDataFlag = caseinfo['reDataFlag']
    except KeyError:
        log.info("未设置返参校验级别，使用最高级别进行报文校验")
        reDataFlag = 'Y'
    try:
        new_res = json.loads(res.text)
        for _k, _v in check_info.items():
            with allure.step(f"校验返回{_k}是否为{_v}"):
                try:
                    assert new_res[_k] == _v, f"校验返回{_k}是否为{str(_v)}失败，返回了{new_res[_k]}"
                except KeyError:
                    log.error(f"{title},该用例返参没有{_k}字段，请关注")

        with allure.step("判断响应消息体和指定返参格式是否一致"):
            if "N" == reDataFlag:
                ret_str = "success"
                log.error(f"{title}设置了不校验返回参数，请关注")
            else:
                ret_str = check_compare_format(reData, new_res, reDataFlag)
            assert "success" == ret_str, f"返参和标准返回报文不一致的节点如下：{ret_str}"

        with allure.step("校验接口响应时间是否超过指定响应时间"):
            # assume(res.elapsed.total_seconds() < check_info[
            #     'total_seconds'], f"接口响应时间超长，实际返回响应时长{res.elapsed.total_seconds()}")
            assert res.elapsed.total_seconds() < total_seconds, f"接口响应时间超长，实际返回响应时长{res.elapsed.total_seconds()}"
    except JSONDecodeError:
        log.error(f"用例{title}，返回报文不是标准json，请检查，返参如下{res}")
        assert False, f"用例{title}，返回报文不是标准json，请检查，返参如下{res}"


# 必填参数校验
def check_res_must(res, assert_type, value, m_title, required, chech_num_m):
    if value is None:
        assert False, f"用例{m_title}进行{assert_type}校验时设置的值是空，请设置有效的校验项或者直接删除该校验项配置"

    try:
        new_res = json.loads(res.text)
        for msg, data in value.items():
            if assert_type == "only_suc":
                yq, sj = data[0], data[1]
                if required == 'Y':
                    with allure.step(f"{msg},必填字段场景"):
                        assert yq != new_res[sj], f"用例{m_title}期望值必填时不等于：{yq}，实际返回值：{new_res}"
                else:
                    with allure.step(f"{msg},非必填字段场景"):
                        assert yq == new_res[sj], f"用例{m_title}期望值必填时等于：{yq}，实际返回值：{new_res}"
            elif assert_type == "erve_time":
                yq, sj = data[chech_num_m], data[-1]
                with allure.step(msg):
                    assert yq == new_res[sj], f"用例{m_title}期望返回值为：{yq}，实际返回值：{new_res}"
    except JSONDecodeError:
        log.error(f"用例{m_title}进行{assert_type}校验时,返参转换失败，返参如下：{res}")
        assert False, f"用例{m_title}，返回参数不是标准json，请检查，返参如下：{res}"


def if_req_contains_part(in_str, re_str):
    if in_str in re_str:
        return True

    for item in re_str:
        if isinstance(item, list):
            if_req_contains_part(in_str, item)
        else:
            if isinstance(item, str) and in_str in item:
                return True
            if in_str == item:
                return True
    return False


def compare_sql_req(sql_data, req_data):
    try:
        for i in range(len(sql_data)):
            m_bd = req_data[i]
            for j in range(len(sql_data[i])):
                if isinstance(m_bd, list):
                    bd = m_bd[j]
                else:
                    bd = m_bd
                flag = check_equals(sql_data[i][j], bd)
                if flag == "success":
                    continue
                else:
                    return f"第{j + 1}个数据： {flag}"
        return "success"
    except Exception as e:
        log.error(f"数据库和接口返参比较异常，报错为{e}")
        return "数据库和接口返参比较异常，数据库返回数据条数大于接口返回数据条数"


def check_equals(ad, bd):
    if isinstance(ad, datetime):
        if "-" in bd:
            bd_time = datetime.strptime(bd, '%Y-%m-%d %H:%M:%S')
        else:
            bd_time = datetime.strptime(bd, '%Y%m%d%H%M%S')
        if ad.timestamp() == bd_time.timestamp():
            return "success"
        else:
            return f"时间不相等，请检查数据库值：{ad}和接口返参值：{bd}"
    elif isinstance(ad, decimal.Decimal):
        if isinstance(bd, float):
            if math.isclose(ad, bd):
                return "success"
            else:
                return f"数值不一致，请检查数据库值：{ad}和接口返参值：{bd}，不一致"
    else:
        if ad == bd or "skip" == ad:
            return "success"
        else:
            return f"数据库值：{ad}，不等于接口返参值：{bd}"
    return "success"


def list_equals(list1, list2):
    if len(list1) == 0:
        if len(list2) == 0:
            return True
        else:
            for item in list2:
                if len(item) == 0:
                    continue
                else:
                    return False
            return True
    else:
        if isinstance(list2[0], list):
            return set(list1) == set(list2[0])
        return set(list1) == set(list2)
