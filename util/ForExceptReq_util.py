import copy
import json

from util.logger_util import LoggerUtil
from util.analy_json import get_json_node, delete_json_node, Del_subtree
from util.ForBoundsReq_util import change_json_node

log = LoggerUtil()


def for_inter_req_ex(in_data, required_info):
    try:
        if isinstance(in_data, dict):
            data = in_data
        else:
            data = json.loads(in_data)
    except Exception:
        log.error(f"非标准json输入，请检查输入{in_data}是否正确")
        return "{}"

    node_names = get_json_node(data, [])
    re_data = []
    i = 0
    break_num = 0
    try:
        skip_flag = required_info[-1]
        if "SKIP" == skip_flag:
            break_num = len(required_info) - 1
        else:
            break_num = 1000
    except Exception as err:
        log.error("获取required_info信息失败")
        log.error(err)

    for node_name in node_names:
        requires = required_info
        try:
            m_data = copy.deepcopy(data)
        except Exception:
            log.error(f"{in_data}不是一个标准格式的json输入，请检查")
            return {}

        check_num_m = {'check_num_m': i}

        if i >= break_num - 1 and 1000 != break_num:
            log.warning(
                f"{node_name}后的参数均为非必填，跳过逐步校验，将{node_names}和其之后的非必填参数全部删除后构造一个统一的校验报文")
            m_r_data = Del_subtree().del_subtree(m_data, node_name)
            m_del_info = {'del_info': node_name + "及其后参数"}
            m_required_info = {'required': "N"}
            m_r_data.update(m_del_info)
            m_r_data.update(m_required_info)
            m_r_data.update(check_num_m)
            re_data.append(m_r_data)
            break

        try:
            m_required = requires[i]
            if "M" == m_required:
                requires_v = "Y"
            else:
                requires_v = m_required
        except Exception:
            requires_v = "N"
            m_required = "N"
            log.warning(node_name + "未配置是否必填，默认设置为非必填")

        required_info_m = {"required": requires_v}
        del_info = {'del_info': node_name}

        if "M" == m_required:
            none_list = ["", None, " ", "  "]
            for none_item in none_list:
                none_in_data = copy.deepcopy(in_data)
                none_data = change_json_node(none_in_data, node_name, none_item)
                none_data.update(del_info)
                none_data.update(required_info_m)
                none_data.update(check_num_m)
                re_data.append(none_data)
        else:
            out_data = delete_json_node(m_data, node_name)
            out_data.update(del_info)
            out_data.update(required_info_m)
            out_data.update(check_num_m)
            re_data.append(out_data)

        i += 1
    return re_data


if __name__ == '__main__':
    date = """
    {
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
    }
    """
    required = ["Y", "Y", "Y", "N", "N", "N", "SKIP"]
    log.info(for_inter_req_ex(date, required))
