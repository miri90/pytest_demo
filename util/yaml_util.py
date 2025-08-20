import yaml
import os
from util.logger_util import LoggerUtil

log = LoggerUtil()


def get_obj_pat():
    return os.path.dirname(__file__).split('XZ_Project')[0] + "XZ_Project\\data\\yaml"


def get_root_path():
    return os.path.dirname(__file__).split('XZ_Project')[0] + "XZ_Project\\"


def read_yaml(yaml_path):
    open_dir = open_dir = os.path.join(get_obj_pat(), yaml_path)
    try:
        with open(open_dir, mode='r', encoding='utf-8') as f:
            value = yaml.load(stream=f, Loader=yaml.FullLoader)
            return value
    except Exception as e:
        log.error(f"读取yaml文件失败，失败文件路径{open_dir}")
        log.error(e)


def read_sql_yaml(yaml_path):
    open_dir = yaml_path
    try:
        with open(open_dir, mode='r', encoding='utf-8') as f:
            value = yaml.load(stream=f, Loader=yaml.FullLoader)
            return value
    except Exception as e:
        log.error(f"读取yaml文件失败，失败文件路径{open_dir}")
        log.error(e)


def read_config_yaml(first_key, second_key=None, third_key=None, four_key=None):
    try:
        with open(str(get_root_path()) + "config.yaml", 'r', encoding='utf-8') as f:
            value = yaml.load(stream=f, Loader=yaml.FullLoader)
            if second_key is None:
                return value[first_key]
            elif third_key is None:
                return value[first_key][second_key]
            elif four_key is None:
                return value[first_key][second_key][third_key]
            else:
                return value[first_key][second_key][third_key][four_key]
    except Exception as e:
        log.error(f"读取yaml配置信息失败，报错信息{e}")


if __name__ == '__main__':
    print(read_yaml('narimap\\getUserInfoByName\\getUserInfoByName_business.yaml'))
    print(read_config_yaml(read_config_yaml("env"), "baseconfig", "baseurl"))
