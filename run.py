import os
import pytest
import shutil

if __name__ == '__main__':
    """
    -s打印用例中的print和log信息
    -v显示更详细的信息
    -m指定执行的用例标签
    --alluredir指定allure报告存放目录
    --clean每次清除历史报告信息
    -n为多线程执行的线程数
    """
    # 仅执行smoke标记的用例，如不配置addopts参数
    # pytest.main(['-n','auto','-m','smoke','-vs','--alluredir','./temp','--clean-alluredir'])
    # 仅执行smoke标记的用例,参数还会自动加载pytest.ini中addopts的配置参数
    # pytest.main(['-count', 'auto', '-m', 'task'])
    # 不带标记执行全量用例
    pytest.main()
    # 输出报告并清除历史
    os.system('allure generate ./temp -o ./reports --clean')
    # 复制allure环境变量展示信息到报告目录下
    shutil.copy2('environment.properties','temp/environment.properties')
