import requests
import pytest
import allure

from util.yaml_util import read_config_yaml
from util.json_util import read_json, convert_json
from util.For_KeyErrGetValue_util import Get_KeyErr_Value
from util.Assert_util import check_res_unit, check_res_universal
from util.logger_util import LoggerUtil

log = LoggerUtil()


@allure.epic("T810自动化")
@allure.feature("任务控制")
@allure.story("任务开始")
@pytest.mark.skip
@pytest.mark.run(order=-30)
class Test_task_start:
    method_url = read_config_yaml(read_config_yaml("env"), "base_config", "url")
    headers = read_config_yaml(read_config_yaml("env"), "base_config", "header")
    all_json_path = "task_control\\task_control_all.json"
    json_path = "task_control\\task_control_start.json"

    pathinfo = read_json(all_json_path)
    method_get = pathinfo['inter_path']
    request_url = method_url + method_get

    @pytest.mark.parametrize('caseinfo', read_json(json_path, 'testcase'))
    def test_task_start(self, caseinfo):
        caseinfo = convert_json(caseinfo, self.json_path)
        title = caseinfo['title']
        allure.dynamic.title(title)
        r = requests.post(url=self.request_url, json=caseinfo['data'], headers=self.headers)

        log.info(f"{title}开始用例通用校验和特有校验")
        log.info(f"请求url地址为：{self.request_url}")
        log.info(f"请求入参为:{caseinfo['data']}")
        log.info(f"请求header为:{self.headers}")
        log.info(f"返回消息体为：{r.text}")

        # 用例通用校验
        check_res_universal(caseinfo, self.pathinfo, r, title)
        # 用例独有逻辑校验
        check_res_unit(caseinfo['result_info'], r, title, self.all_json_path)
        # 用例sleep间隔
        Get_KeyErr_Value().case_sleep(caseinfo)
