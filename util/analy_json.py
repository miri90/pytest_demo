import json

from util.logger_util import LoggerUtil

log = LoggerUtil()


# 删除指定节点，如果有子节点一并删除，无法单独删除父节点
def delete_json_node(json_data, node):
    if node in json_data:
        del json_data[node]
    elif isinstance(json_data, dict):
        for key, v in json_data.items():
            if key == node:
                del json_data[key]
            elif isinstance(v, (dict, list)):
                delete_json_node(v, node)
    elif isinstance(json_data, (list, tuple)):
        for item in json_data:
            if isinstance(item, dict):
                delete_json_node(item, node)
    else:
        log.error("无可删除节点")
    return json_data


# 查询所有父，子节点，并返回数组，子节点不拼接父节点名称
def get_json_node(json_obj, output):
    if output is None:
        output = []
    if isinstance(json_obj, dict):
        # 逻辑需要进一步确认
        try:
            for node in json_obj:
                output.append(node)
                get_json_node(json_obj[node], output)
        except Exception as err:
            log.debug(err)
    elif isinstance(json_obj, (list, tuple)):
        try:
            for item in json_obj:
                get_json_node(item, output)
        except Exception as err:
            log.debug(err)
    return output


def get_data_node(data, output):
    if not data:
        return None
    get_json_node(data, output)
    return list(set(output))


# 获取多层json中任一节点的value，有重名返回多个
def get_json_node_value(data, key, result=None):
    if result is None:
        result = []
    if isinstance(data, dict):
        for k, v in data.items():
            if k == key:
                result.append(v)
            else:
                get_json_node_value(v, key, result)
    elif isinstance(data, (list, tuple)):
        for item in data:
            get_json_node_value(item, key, result)
    return result


def get_json_node_only_one(data, key):
    m_result = get_json_for_only_one(data, key, result=None, num=0)
    result = []
    path_deep = 0
    log.debug(result)
    for item in m_result:
        for k, v in item.items():
            if path_deep == 0:
                result.append(v)
                path_deep = int(k)
            elif path_deep > k:
                path_deep = int(k)
                result.clear()
                result.append(v)
            elif path_deep == k:
                result.append(v)
    return result


def get_json_for_only_one(data, key, result=None, num=0):
    if result is None:
        result = []
    if isinstance(data, dict):
        for k, v in data.items():
            if k == key:
                result.append({num:v})
            else:
                get_json_for_only_one(v, key, result, num=num+1)
    elif isinstance(data, (list, tuple)):
        for item in data:
            get_json_for_only_one(item, key, result, num=num+1)
    return result


# 获取多个node的返回值，且如果第一层为dict解析为list
def get_json_node_value_list(data, key, results=None):
    if results is None:
        results = []
    if isinstance(key, list):
        mid_results = []
        key_l = len(key)
        if key[-1] == "only_one_flag":
            key_l -= 1
            for i in range(key_l):
                result = get_json_node_only_one(data, key[i])
                result = dict_to_list(result)
                mid_results.append(result)
        else:
            for i in range(len(key)):
                result = get_json_node_value(data, key[i])
                result = dict_to_list(result)
                mid_results.append(result)
        for k in range(len(mid_results[0])):
            mid_result = []
            for j in range(len(key)):
                try:
                    m_item = mid_result[j][k]
                    if isinstance(m_item, list):
                        for mm_item in m_item:
                            mid_result.append(mm_item)
                    else:
                        mid_result.append(m_item)
                except IndexError as e:
                    log.error(f"数组发生越界异常，有节点存在不同层级重名，请将重名节点独立检查")
                    log.error(e)
            results.append(mid_result)
        return results
    else:
        result = get_json_node_value(data, key)
        for item in result:
            mid_result = dict_to_list(item)
            if isinstance(mid_result, list):
                if isinstance(mid_result[0], list):
                    for i in range(len(mid_result)):
                        results.append(mid_result[i])
                else:
                    results.append(mid_result)
            else:
                results.append([mid_result])
        return results


# 将dict解析为list
def dict_to_list(if_dict):
    dict_list = []
    if isinstance(if_dict, dict):
        mid_list = flatten_dict(if_dict)
        dict_list.append(mid_list)
        return dict_list
    elif isinstance(if_dict, list):
        for item in if_dict:
            if isinstance(item, dict):
                mid_list = dict_to_list(item)
                if isinstance(mid_list, list):
                    for m_item in mid_list:
                        dict_list.append(m_item)
                else:
                    dict_list.append(mid_list)
            else:
                dict_list.append(item)
        return dict_list
    else:
        return if_dict


# 将多层dict解析为一层list
def flatten_dict(data):
    out = []

    def flatten(dict_data):
        if isinstance(dict_data, dict):
            for _v in dict_data.values():
                if isinstance(_v, dict):
                    flatten(_v)
                else:
                    out.append(_v)
        elif isinstance(dict_data, (list, tuple)):
            for _item in dict_data:
                if isinstance(_item, dict):
                    flatten(_item)
                else:
                    out.append(_item)
        else:
            out.append(dict_data)

    flatten(data)
    return out


class Del_subtree:
    del_flag = False

    def del_subtree(self, data, node):
        if isinstance(data, dict):
            for k, v in list(data.items()):
                if k == node or self.del_flag:
                    del data[k]
                    self.del_flag = True
                self.del_subtree(v, node)
        elif isinstance(data, (list, tuple)):
            for item in data:
                self.del_subtree(item, node)
        return data


if __name__ == '__main__':
    inf = [{'eff_start': '2024-04-28 12:00:00', 'eff_end': '2024-04-28 12:00:00', 'option': {'sub': 0, 'river': '3'}},
           {'eff_start': '2024-04-28 12:00:00', 'eff_end': '2024-04-28 12:00:00', 'option': {'sub': 0, 'river': '3'}},
           {'eff_start': '2024-04-28 12:00:00', 'eff_end': '2024-04-28 12:00:00', 'option': {'sub': 0, 'river': '3'}}]

    # log.info(dict_to_list(inf))

    data_d = {
        "a": 1,
        "b": {
            "ba": 1,
            "b3": 3,
            "b4": [{
                "b42": 42,
                "dd": [
                    {
                        "b41": "aaa",
                    }
                ],
                "b41": 41
            }]
        }
    }

    data_d2 = {
        "status": "000000",
        "errors": "success",
        "message": "success",
        "count": 0,
        "result": {
            "records": [
                {
                    "maintOrg": "008df5db70319f73e0508eoabd9b00xl",
                    "effectStartTime": "2024-06-12 20:00:00",
                    "city": "国网甘肃电力",
                    "towerWarningData": [
                        {
                            "maintOrg": "008df5db70319f73e0508eoabd9b0103",
                            "effectStartTime": "2024-06-12 20:00:00",
                            "city": "国网甘肃电力",
                            "provinceCode": "008df5db70319f73e0508eoabd9b0002",
                            "maintName": "杆塔的运维单位",
                            "alertLevel": 3,
                            "branchName": "西北",
                            "preTime": "2024-06-12 20:00:00",
                            "effectEndTime": "2024-06-13 20:00:00",
                            "poleOrder": 65,
                            "source": "20020030052",
                            "lineWarningId": "06fb486c-7e2a-4c99-abe5-201f78d4fa51",
                            "branchCode": "8a812897493378a00149567b8faa6726",
                            "areaCode": "620000",
                            "damageId": "GEOD_Alert_20020030052_2024061220_2024061220_20240613xl",
                            "province": "国网甘肃电力0103",
                            "poleName": "65#",
                            "alterLevel": 3,
                            "aging": 1440,
                            "towerPsrId": "B97B3A72-A9C6-4039-96A0-13B41C21BC84-190103",
                            "towerPsrName": "65#",
                            "poleId": "B97B3A72-A9C6-4039-96A0-13B41C21BC84-190103"
                        }
                    ],
                    "provinceCode": "008df5db70319f73e0508eoabd9b0002",
                    "maintName": "运维单位标识",
                    "alertLevel": 3,
                    "linePsrId": "B97B3A72-A9C6-4039-96A0-13B41C21BC84-191xl",
                    "branchName": "西北",
                    "preTime": "2024-06-12 20:00:00",
                    "effectEndTime": "2024-06-13 20:00:00",
                    "source": "20020030052",
                    "voltage": "85",
                    "branchCode": "8a812897493378a00149567b8faa6726",
                    "areaCode": "620000",
                    "linePsrName": "±800kV天中线",
                    "damageId": "GEOD_Alert_20020030052_2024061220_2024061220_20240613xl",
                    "province": "国网甘肃电力xl",
                    "alterLevel": 3,
                    "aging": 1440,
                    "childSection": "65"
                }
            ],
            "total": 1,
            "size": 1,
            "current": 1,
            "orders": [],
            "searchCount": True,
            "pages": 1
        }
    }

    log.info(get_json_node_only_one(data_d, "b41"))
    log.info(get_json_node_only_one(data_d2, "province"))
