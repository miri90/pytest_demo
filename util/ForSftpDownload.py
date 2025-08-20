import time
import paramiko
import os
from util.ForConfigRsa import Symmetric
from util.yaml_util import read_config_yaml
from util.logger_util import LoggerUtil

log = LoggerUtil()


def download__sftp(force_flag = True):
    hostname = read_config_yaml(read_config_yaml("env"), "server_info", "hostname")
    username = read_config_yaml(read_config_yaml("env"), "server_info", "username")
    password = read_config_yaml(read_config_yaml("env"), "server_info", "password")
    remote_folder = read_config_yaml(read_config_yaml("env"), "server_info", "sql_path")
    local_folder = 'D:/pyFile/XZ_Project/database/robot_sc80.db'

    # 创建SFTP客户端
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname, username=username, password=password, port=22)

    sftp = ssh.open_sftp()

    local_path = os.path.join(local_folder,'robot_sc80.db')
    # 确保本地文件夹存在
    if not os.path.exists(local_path):
        os.makedirs(local_path)
    else:
        if os.path.exists(local_folder):
            dif_time = time.time() - os.path.getctime(local_folder)
            log.debug(dif_time)
            if dif_time > 3600 or force_flag:
                os.remove(local_folder)
            else:
                return "文件10分钟内更新，不再再次下载"

    sftp.get(remote_folder, local_folder)

    remote_stat = sftp.stat(remote_folder)
    size_remote = remote_stat.st_size

    for _i in range(300):
        if os.path.exists(local_folder):
            log.debug(f"{size_remote},{os.path.getsize(local_folder)}")
            if size_remote == os.path.getsize(local_folder):
                log.debug(f"{size_remote},{os.path.getsize(local_folder)}")
                time.sleep(1)
                break
            else:
                log.debug(f"{size_remote},{os.path.getsize(local_folder)}")
                time.sleep(0.1)
        else:
            time.sleep(0.1)

    # 关闭SFTP和SSH连接
    sftp.close()
    ssh.close()

    return "success"


def upload_file(local_file, remote_file):
    # 使用示例
    hostname = read_config_yaml(read_config_yaml("env"), "server_info", "hostname")
    username = read_config_yaml(read_config_yaml("env"), "server_info", "username")
    password = Symmetric().decrypt_message(
        read_config_yaml(read_config_yaml("env"), "server_info", "password"))

    port = 22
    # 创建SSH对象
    ssh = paramiko.SSHClient()

    # 允许连接不在know_hosts文件中的主机
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    # 连接服务器
    ssh.connect(hostname, port, username, password)

    # 使用SFTP客户端传输文件
    sftp = ssh.open_sftp()

    try:
        # 上传文件
        sftp.put(local_file, remote_file)
        return True
    except Exception as e:
        log.error(e)
        return False
    finally:
        # 关闭SFTP连接
        sftp.close()
        # 关闭SSH连接
        ssh.close()

if __name__ == '__main__':
    # download_folder_via_sftp()

    local_file_path = 'D:/pyFile/XZ_Project/database/robot_sc80.db'
    remote_file_path = '/home/xzrobot/test_upload/robot_sc80.db'
    upload_file(local_file_path, remote_file_path)
