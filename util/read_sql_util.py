import os
from util.logger_util import LoggerUtil
from util.yaml_util import read_config_yaml
from util.ForObjPath_util import get_obj_pat

log = LoggerUtil()


def read_sql_file(path_name, filename):
    mid_path = path_name.split("/")
    real_path = mid_path[0] + os.path.sep + mid_path[1]
    db_info = read_config_yaml("db_info_dict", mid_path[0])
    open_dir = get_obj_pat("data/sql") + real_path + os.path.sep + filename
    try:
        with open(open_dir, 'r', encoding='utf-8-sig', errors='ignore') as file:
            sql_content = file.read()
            return sql_content, db_info
    except FileNotFoundError:
        log.error(f"SQL 文件 {open_dir} 不存在，请检查路径")
    except PermissionError:
        log.error(f"SQL 文件 {open_dir} 权限不足，无法读取")
    except UnicodeDecodeError as e:
        log.error(f"SQL 文件 {open_dir} 编码错误（非 UTF-8）：{str(e)}")
    except Exception as e:
        log.error(f"SQL 文件 {open_dir} 读取失败（未知错误）：{str(e)}", exc_info=True)
    return "", db_info  # 失败时返回 None 或空值，避免误用 db_info


def delete_delimiter(sql_commands):
    delimiter = ";"
    mid_queries = sql_commands.split(delimiter)
    queries = []
    for re_str in mid_queries:
        queries.append(re_str.strip())
    re_queries = [element for element in queries if element]
    return re_queries
