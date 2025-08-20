import json
from util.logger_util import LoggerUtil

log = LoggerUtil()


# 对比两个数组的元素和元素值的类型是否一致
def check_compare_format(in_json_obj, re_json_obj, reDataFlag):
    try:
        in_json_obj = json.loads(in_json_obj)
        re_json_obj = json.loads(re_json_obj)
    except Exception:
        if isinstance(in_json_obj, (list, dict)) and isinstance(re_json_obj, (list, dict)):
            in_json_obj = in_json_obj
            re_json_obj = re_json_obj
        else:
            log.error(f"非标准json输入，请检查{in_json_obj}是否正确")
            return f"非标准json输入，请检查{in_json_obj}是否正确"
    mid_in_list = returnJsonNode().get_json_nodes(in_json_obj, result="")
    mid_re_list = returnJsonNode().get_json_nodes(re_json_obj, result="")
    if "L" == reDataFlag:
        in_list = del_dict_node(mid_in_list, '_nodes')
        re_list = del_dict_node(mid_re_list, '_nodes')
    elif isinstance(reDataFlag, list):
        in_list = del_dict_node(mid_in_list, '_nodes')
        re_list = del_dict_node(mid_re_list, '_nodes')
        for char in reDataFlag:
            in_list = del_dict_node(mid_in_list, char)
            re_list = del_dict_node(mid_re_list, char)
    else:
        in_list = mid_in_list
        re_list = mid_re_list
    ret = is_type_equals(in_list, re_list)

    return ret


def del_dict_node(data, char):
    try:
        for k in list(data.keys()):
            if char in k:
                del data[k]
    except Exception as e:
        log.error(f"循环删除指定节点时出错，{e}")
    return data


# 使用自定义的编码格式，防止dumps方法转换的时候将int默认转换为str
class CustomJsonEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, int):
            return o
        return json.JSONEncoder.default(self, o)


# 判断两个列表的元素，是否类型一致
def is_type_equals(inlist, relist):
    try:
        inlist_keys = sorted(list(inlist.keys()))
        relist_keys = sorted(list(relist.keys()))
    except Exception as e:
        log.error(f"获取返参比较报文节点列表失败，{e}")
        return "获取返参比较报文节点列表失败"
    diff = list(set(inlist_keys).difference(relist_keys))
    diff.extend((list(set(relist_keys).difference(inlist_keys))))
    if len(diff) == 0:
        # inlist_json = json.loads(json.dumps(inlist, cls=CustomJsonEncoder, ensure_ascii=False)
        inlist_json = inlist
        relist_json = relist
        for k, v in relist_json.items():
            try:
                if type(v) is type(inlist_json[k]) or v in ("NULL", "", "null", "None") or v is None:
                    continue
                else:
                    re_str = f"返回报文中键值{str(k)}的数据：{v}类型和reData中的：{inlist_json[k]}不一致，且不为空"
                    return re_str
            except Exception:
                re_str = f"比较对象中键值{str(k)}数据类型无法正常转换，请确认reData和返回报文中该参数原始值"
                return re_str
        return "success"
    else:
        return diff


# 查询json所有父子节点并返回数组，子节点拼接父节点的名称
class returnJsonNode:
    def __init__(self):
        self.json_obj_s = {}

    def get_json_nodes(self, json_obj: dict, result=""):
        if isinstance(json_obj, dict):
            for k, v in json_obj.items():
                if result == "":
                    if isinstance(v, (dict, list, tuple)):
                        self.json_obj_s[k + '.' + get_nodes_num(v)] = "仅用于根节点占位"
                    self.get_json_nodes(v, k)
                else:
                    self.get_json_nodes(v, result + '.' + f'{k}')
                    if isinstance(v, (dict, list, tuple)):
                        self.json_obj_s[result + '.' + f'{k}' + '.' + get_nodes_num(v)] = "仅用于根节点占位"
        # 检测是否列表或元组
        elif isinstance(json_obj, (list, tuple)):
            if len(json_obj) > 0:
                if isinstance(json_obj[0], dict):
                    for item in json_obj:
                        self.get_json_nodes(item, result)
                        self.json_obj_s[result + '.' + get_nodes_num(item)] = "仅用于根节点占位"
                else:
                    self.json_obj_s[result + '.' + '0_nodes'] = "仅用于根节点占位"
            else:
                self.json_obj_s[result] = json_obj
        else:
            self.json_obj_s[result] = json_obj
        return self.json_obj_s


def get_nodes_num(json_data):
    if isinstance(json_data, dict):
        num = 0
        for _, v in json_data.items():
            num = num + 1
        return str(num) + "_nodes"
    elif isinstance(json_data, (list, tuple)):
        if len(json_data) > 0:
            if isinstance(json_data[0], dict):
                return get_nodes_num(json_data[0])
            else:
                return "is a list"
        else:
            return "0_nodes"
    else:
        return json_data


if __name__ == '__main__':
    data1 = {
        "a": "1",
        "b": 2,
        "c": {
            "c1": [],
            "c2": {
                "dd": [1, 3],
                "ddd": "sdss"
            }
        }
    }
    data2 = {
        "a": "1",
        "b": 2,
        "c": {
            "c1": [],
            "c2": {
                "dd": [1, 3],
                "ddd": "sdss"
            }
        }
    }
    date_xz = {'success': True, 'code': 200, 'message': 'success', 'data': None}
    log.info(returnJsonNode().get_json_nodes(date_xz))
