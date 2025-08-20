import json
import time

import requests
import pytest
import allure

from util.yaml_util import read_config_yaml
from util.logger_util import LoggerUtil
from util.ForRunShell import SSH_Shell
from util.ForSftpDownload import upload_file

log = LoggerUtil()


@allure.epic("T810自动化")
@allure.feature("地图管理")
@allure.story("预置地图")
@pytest.mark.business
@pytest.mark.run(order=1)
class Test_pre_map:
    method_url = read_config_yaml(read_config_yaml("env"), "base_config", "url")
    headers = read_config_yaml(read_config_yaml("env"), "base_config", "header")
    map_info = read_config_yaml(read_config_yaml("env"),"pre_map_info")
    # 上传预置地图文件
    local_file_path = f"D:/pyFile/XZ_Project/maps/{map_info['map_file']}"
    remote_file_path = f"/userdata/xzrobot/maps/{map_info['map_file']}"

    create_map_url = "/sc80_gateway/map/create"
    save_map_url = "/sc80_gateway/map/save"
    request_url_c = method_url + create_map_url
    request_url_s = method_url + save_map_url
    check_command = f"SELECT count(*) FROM map where name = '{map_info['map_name']}';"

    def test_map_create(self):
        check_pre = SSH_Shell().ssh_sql(self.check_command)
        if check_pre == "0":
            self.map_pre_inter() # 使用接口创建地图
            # self.map_pre_sql() # 使用sql创建地图
            time.sleep(5)
        elif check_pre == "1":
            # assert False, "预置地图失败，已存在同名地图，请先删除！"
            # 重置系统
            self.sys_reset()
            time.sleep(30)
            # 创建预置
            self.map_pre_inter()
        else:
            assert False, f"预置地图失败，{check_pre}！"

    def map_pre_inter(self):
        up_res = upload_file(self.local_file_path, self.remote_file_path)
        assert up_res, f"地图文件上传失败，预置地图不成功,{up_res}"
        #解压地图文件
        tar_command = f"cd /userdata/xzrobot/maps && tar -xzvf {self.map_info['map_file']} && rm -rf {self.map_info['map_file']}"
        tar_pre_info = SSH_Shell().ssh_shell(tar_command)
        log.debug(tar_pre_info)
        # 开始建图
        map_create = {"command": "START"}
        map_save = {
            "building": self.map_info['map_building'],
            "floor": self.map_info['map_floor'],
            "map_name": self.map_info['map_name']
        }
        c_r = requests.post(url=self.request_url_c, json=map_create, headers=self.headers)
        log.debug(c_r.text)
        if json.loads(c_r.text)['code'] == 200:
            time.sleep(20)
            s_r = requests.post(url=self.request_url_s, json=map_save, headers=self.headers)
            log.debug(s_r.text)
            if json.loads(s_r.text)['code'] == 200:
                map_uuid = json.loads(s_r.text)['data']['map_uuid']
                map_command = f"update map set uuid='{self.map_info['map_uuid']}',update_time={int(time.time()*1000)} where name='{self.map_info['map_name']}';"
                map_pre_info = SSH_Shell().ssh_sql(map_command)
                log.debug(map_pre_info)
                # 清理中间地图uuid
                clear_command = f"rm -rf /userdata/xzrobot/maps/map_{map_uuid}"
                clear_pre_info = SSH_Shell().ssh_shell(clear_command)
                log.debug(clear_pre_info)
                time.sleep(5)
            else:
                assert False, "预置地图失败，无法保存地图，请检查！"
        else:
            assert False, "预置地图失败，无法创建地图，请检查！"

    def map_pre_sql(self):
        # 上传预置地图文件
        up_res = upload_file(self.local_file_path, self.remote_file_path)
        assert up_res, f"地图文件上传失败，预置地图不成功,{up_res}"
        # 解压地图文件
        tar_command = f"cd /userdata/xzrobot/maps && tar -xzvf {self.map_info['map_file']} && rm -rf {self.map_info['map_file']}"
        tar_pre_info = SSH_Shell().ssh_shell(tar_command)
        log.debug(tar_pre_info)

        create_map_sql = f"""
                insert into map (building,floor,name,uuid,position,resolution,update_time) 
                select '{self.map_info['map_building']}','{self.map_info['map_floor']}','{self.map_info['map_name']}',
                {self.map_info['map_uuid']},position,resolution,{int(time.time() * 1000)} 
                from map limit 1;
                """
        pre_info = SSH_Shell().ssh_sql(create_map_sql)
        log.debug(pre_info)

    def sys_reset(self):
        del_json = {"order": "DELETE"}
        del_url = self.method_url + "/sc80_gateway/device/reset"
        del_r = requests.post(url=del_url, json=del_json, headers=self.headers)
        log.debug(del_r.text)
