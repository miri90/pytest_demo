import json
import os
from util.ForFunData_util import Get_Fun_Data
from util.yaml_util import read_config_yaml
from util.ForRunShell import SSH_Shell
from util.ForBoundsReq_util import Replace_json_node
from util.analy_json import get_json_node_value, get_data_node
from util.logger_util import LoggerUtil

log = LoggerUtil()


def get_obj_pat():
    return os.path.dirname(__file__).split('XZ_Project')[0] + "XZ_Project\\data\\json"


def read_json(json_path, read_name=None):
    open_dir = os.path.join(get_obj_pat(), json_path)
    try:
        with open(open_dir, mode='r', encoding='utf-8-sig', errors='ignore') as f:
            if read_name is None:
                value = json.load(f)
            else:
                _value = json.load(f)
                try:
                    case_name = read_config_yaml(read_config_yaml('env'),'case_name')
                    # log.debug(case_name)
                    value = _value[case_name]
                except KeyError:
                    value = _value['testcase']
            return value
    except Exception as e:
        log.error(f"读取json文件失败，失败文件路径{open_dir}")
        log.error(e)

def convert_json(json_data, open_dir):
    try:
        value = json_data
        all_nodes = get_data_node(value['data'], [])
        if all_nodes is None:
            return value
        for node_name in all_nodes:
            if node_name in ['id', 'map_id', 'path_id', 'map_name', 'name', 'mapId']:
                fun_nv = get_json_node_value(value, node_name, [])
                # log.debug(fun_nv)
                for j in range(len(fun_nv)):
                    if isinstance(fun_nv[j], str):
                        if fun_nv[j].startswith("get_fun_"):
                            fun_v = eval(f"Get_Fun_Data().{fun_nv[j]}")
                            log.debug(f"fun_v is {fun_v}")
                            value = Replace_json_node().replace_json_node(value, node_name, fun_v, j)
                        elif fun_nv[j].startswith("select"):
                            id_new = convert_int(SSH_Shell().ssh_sql(fun_nv[j]), node_name)
                            value = Replace_json_node().replace_json_node(value, node_name, id_new, j)
        return value
    except Exception as err:
        log.error(f"{open_dir}文件中的函数转换失败，请检查{err}")
        return False

def convert_int(s, node_name):
    if s.isdigit() and node_name in ['id', 'map_id', 'mapId']:
        return int(s)
    else:
        return s


if __name__ == '__main__':
    data = {
        "date_time": "get_fun_time_format(for_mat='%Y-%m-%d %H:%M:%S')",
        "test": "sss"
    }
    _v = read_json("task_control\\task_control.json","testcase")
    # read_json("nav_point\\nav_point.json","testcase")
    log.debug(_v)
