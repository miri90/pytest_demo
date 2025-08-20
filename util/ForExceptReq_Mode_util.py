import json

from util.logger_util import LoggerUtil
from util.ForExceptReq_util import for_inter_req_ex

log = LoggerUtil()


def for_inter_mode_req_ex(in_data, required_info):
    re_data = []
    try:
        if isinstance(in_data, dict):
            data = in_data
        else:
            data = json.loads(in_data)
    except Exception:
        log.error(f"非标准json输入，请检查输入{in_data}是否正确")
        return "{}"

    try:
        add_in_data = data['add_data']
    except KeyError:
        add_in_data = data
    try:
        if isinstance(required_info, dict):
            add_required_info = required_info['add_required_info']
        else:
            add_required_info = required_info
    except KeyError:
        add_required_info = required_info

    add_re_data = for_inter_req_ex(add_in_data, add_required_info)

    try:
        del_in_data = data['del_data']
        if isinstance(required_info, dict):
            del_required_info = required_info['del_required_info']
        else:
            del_required_info = required_info
        if len(del_in_data) == 0:
            del_in_data = add_in_data
        if len(del_required_info) == 0:
            del_required_info = add_required_info
        del_re_data = for_inter_req_ex(del_in_data, del_required_info)
    except KeyError:
        log.warning("delete接口无入参设置，使用add接口参数")
        del_required_info = None
        del_in_data = add_in_data
        del_re_data = []

    if add_required_info == del_required_info or del_required_info is None:
        for item in add_re_data:
            m_r_data = {"add_data": item, "del_data": item}
            re_data.append(m_r_data)
    else:
        if len(add_re_data) < len(del_re_data):
            log.error(
                "删除报文入参 多于 新增场景准备校验的入参个数，该场景下删除场景异常校验，将不完全，请重新设计入参结构！！！")
        for i in range(len(add_re_data)):
            if i < len(del_re_data):
                if add_re_data[i]['required'] == del_re_data[i]['required']:
                    m_r_data = {"add_data": add_re_data[i], "del_data": del_re_data[i]}
                    re_data.append(m_r_data)
                elif add_re_data[i]['required'] == "Y":
                    m_r_data = {"add_data": add_re_data[i], "del_data": None}
                    re_data.append(m_r_data)
                elif add_re_data[i]['required'] == "N":
                    m_del_in_data = del_in_data
                    m_del_in_data.update({"required": "N"})
                    m_del_in_data.update({"check_num_m": add_re_data[i]['check_num_m']})
                    m_r_data = {"add_data": add_re_data[i], "del_data": None}
                    re_data.append(m_r_data)
            else:
                if add_re_data[i]['required'] == "Y":
                    m_r_data = {"add_data": add_re_data[i], "del_data": None}
                    re_data.append(m_r_data)
                elif add_re_data[i]['required'] == "N":
                    m_del_in_data = del_in_data
                    m_del_in_data.update({"required": "N"})
                    m_del_in_data.update({"check_num_m": add_re_data[i]['check_num_m']})
                    m_r_data = {"add_data": add_re_data[i], "del_data": m_del_in_data}
                    re_data.append(m_r_data)

    return re_data


if __name__ == '__main__':
    date = """
    {
    "add_data":{
        "a":0,
            "b":[],
            "c":{
                "c1":"",
                "c2":"",
                "c3":"",
                "c4":["","2"]
            },
            "d":[],
            "size":0
    },
    "del_data":{
        "a":0,
        "b":[],
        "c":{
            "c1":"",
            "c2":"",
            "c3":"",
            "c4":["","2"]
        }
    }
    }
    """
    requires = {
        "add_required_info": ["Y", "Y", "Y", "N", "N", "N", "SKIP"],
        "del_required_info": ["Y", "Y", "Y", "N", "SKIP"]
    }
    log.info(for_inter_mode_req_ex(date, requires))
