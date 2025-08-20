import copy
import json
from util.logger_util import LoggerUtil
from util.analy_json import get_json_node_value
from util.ForFunData_util import Get_Fun_Data

log = LoggerUtil()


def change_json_node(c_data, node, new_value, index=0):
    if isinstance(c_data, (dict, list, tuple)):
        json_data = c_data
    else:
        json_data = json.load(c_data)
    if isinstance(node, str):
        if isinstance(new_value, str) and new_value.startswith("get_fun_"):
            new_value = eval(f"Get_Fun_Data().{new_value}")
        case_data = Replace_json_node().replace_json_node(json_data, node, new_value, index)
        return case_data
    elif isinstance(node, list):
        # 兼容[dict ,dict]的特殊情况
        if isinstance(node[0], dict):
            return node
        case_data = copy.deepcopy(json_data)
        for i in range(len(node)):
            try:
                update_value = new_value[i]
                if isinstance(update_value, str) and update_value.startswith("get_fun_"):
                    place_value = eval(f"Get_Fun_Data().{update_value}")
                else:
                    place_value = update_value
            except Exception:
                log.error(f"{node}参数替换发生错误，请检查")
                place_value = None
            case_data = Replace_json_node().replace_json_node(case_data, node[i], place_value, index)
        return case_data
    elif isinstance(node, dict):
        return node
    else:
        log.error(f"非标准json输入，请检查输入{node}是否正确")
        return "{}"


class Replace_json_node:
    def __init__(self):
        self.start_index = 0

    def replace_json_node(self, json_data, node, new_value, index):
        try:
            if isinstance(json_data, dict):
                for k, v in json_data.items():
                    if k == node:
                        if self.start_index == index:
                            json_data[k] = new_value
                            self.start_index += 1
                        else:
                            self.start_index += 1
                    elif isinstance(v, dict):
                        self.replace_json_node(v, node, new_value, index)
                    elif isinstance(v, (list, tuple)):
                        for item in v:
                            self.replace_json_node(item, node, new_value, index)
            elif isinstance(json_data, (list, tuple)):
                for item in json_data:
                    self.replace_json_node(item, node, new_value, index)
        except Exception as e:
            log.error(f"删除节点异常，请检查{json_data}")
            log.error(f"报错消息如下：{e}")
            json_data = {}

        return json_data


def get_add_del_in_data(res, pathinfo, del_data):
    try:
        add_to_del_nodes = pathinfo['get_add_del_in_data']
    except KeyError:
        add_to_del_nodes = None

    if add_to_del_nodes is None or len(add_to_del_nodes) == 0:
        return del_data
    else:
        json_str = json.loads(res.text)
        add_res = get_json_node_value(json_str, add_to_del_nodes[0], [])
        if add_res[0] is None:
            return del_data
        else:
            case_data = change_json_node(del_data, add_to_del_nodes[1], add_res[0])
    return case_data


if __name__ == '__main__':
    data = {
        "date_time": "get_fun_time_format(for_mat='%Y-%m-%d %H:%M:%S')",
        "test": "sss"
    }
