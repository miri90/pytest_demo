import time
import threading
import paramiko
from queue import Queue
from util.yaml_util import read_config_yaml
from util.ForConfigRsa import Symmetric
from util.logger_util import LoggerUtil

log = LoggerUtil()

class SSH_Shell:
    server_ip = read_config_yaml(read_config_yaml("env"), "server_info", "hostname")
    username = read_config_yaml(read_config_yaml("env"), "server_info", "username")
    passwd = Symmetric().decrypt_message(
        read_config_yaml(read_config_yaml("env"), "server_info", "password"))

    def ssh_shell(self, commands, timeout=6):
        # 创建SSH对象
        client = paramiko.SSHClient()
        # 允许连接不在know_hosts文件中的主机
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        re_data = []
        try:
            # 连接服务器
            client.connect(hostname=self.server_ip, username=self.username, password=self.passwd, port=22, timeout=timeout)
            # 执行ROS2命令
            log.debug(f"执行命令: {commands}")
            stdin, stdout, stderr = client.exec_command(commands)

            # 等待命令执行完成(对于长时间运行的命令可能需要调整)
            time.sleep(3)  # 给命令一些时间开始执行

            # 读取输出
            output = stdout.read().decode('utf-8').strip()
            error = stderr.read().decode('utf-8').strip()

            if output:
                re_data.append(output)
            if error:
                re_data.append(error)
            return '\n'.join(re_data)
        except Exception as e:
            log.error(f"发生错误: {str(e)}")
        finally:
            # 关闭连接
            client.close()

    def ssh_ros_echo(self, commands, timeout=6):
        # 拼接ros2环境变量和命令
        command = f"""
        source /opt/ros/humble/setup.bash && 
        source /oem/xzrobot/titan_runtime/install/setup.bash && 
        {commands}
        """
        # 创建SSH对象
        client = paramiko.SSHClient()
        # 允许连接不在know_hosts文件中的主机
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        output_queue = Queue()
        output = []
        try:
            # 连接服务器
            client.connect(hostname=self.server_ip, username=self.username, password=self.passwd, port=22)
            log.debug(f"开始监听主题或node节点")
            stdin, stdout, stderr = client.exec_command(command)
            time.sleep(1)
            # 实时读取输出
            def read_output(stream, queue):
                while True:
                    line = stream.readline()
                    if line == '':
                        break
                    if line:
                        queue.put(line.strip())

            # 启动标准输出和错误输出的线程
            stdout_thread = threading.Thread(target=read_output, args=(stdout, output_queue))
            stderr_thread = threading.Thread(target=read_output, args=(stderr, output_queue))

            stdout_thread.daemon = True
            stderr_thread.daemon = True
            stdout_thread.start()
            stderr_thread.start()

            # 设置超时后退出
            timeout_thread = threading.Thread(target=lambda: (
                time.sleep(timeout),
                client.close() if client.get_transport() and client.get_transport().is_active() else None
            ))
            timeout_thread.daemon = True
            timeout_thread.start()

            # 等待命令执行完成或超时
            while (stdout_thread.is_alive() or stderr_thread.is_alive() or
                   timeout_thread.is_alive() or client.get_transport() and client.get_transport().is_active()):
                time.sleep(0.1)
                # 从队列中获取所有可用输出
                while not output_queue.empty():
                    output.append(output_queue.get())

            # 获取队列中剩余的所有输出
            while not output_queue.empty():
                output.append(output_queue.get())

            return '\n'.join(output)

        except Exception as e:
            return f"发生错误: {str(e)}"

        finally:
            client.close()


    def ssh_sql(self, commands, timeout=6):
        # 拼接ros2环境变量和命令
        command = f"""
        sqlite3 /userdata/xzrobot/database/robot_sc80.db "{add_semicolon(commands)}"
        """
        # 创建SSH对象
        client = paramiko.SSHClient()
        # 允许连接不在know_hosts文件中的主机
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        re_data = []
        try:
            # 连接服务器
            client.connect(hostname=self.server_ip, username=self.username, password=self.passwd, port=22, timeout=timeout)
            # 执行ROS2命令
            log.debug(f"执行命令: {command}")
            stdin, stdout, stderr = client.exec_command(command)

            # 等待命令执行完成(对于长时间运行的命令可能需要调整)
            time.sleep(3)  # 给命令一些时间开始执行

            # 读取输出
            output = stdout.read().decode('utf-8').strip()
            error = stderr.read().decode('utf-8').strip()

            if output:
                re_data.append(output)
            if error:
                re_data.append(error)
            return '\n'.join(re_data)
        except Exception as e:
            log.error(f"发生错误: {str(e)}")
        finally:
            # 关闭连接
            client.close()


def add_semicolon(s):
    if not s.endswith(';'):
        s += ';'
    return s


if __name__ == '__main__':
    chmod_command = f"""
    cd /home/xzrobot/test_zcg &&
    touch test_zcg.test
    """
    # shell_put = SSH_Shell().ssh_shell(chmod_command)
    # log.info(shell_put)

    sqlite3_command = f"SELECT * FROM map"
    sql_put  = SSH_Shell().ssh_sql(sqlite3_command)
    log.info(sql_put)

    ros_topic_command = f"ros2 topic list"
    ros2_topic_name = f"ros2 topic echo /ws_info"

    # ros_put = SSH_Shell().ssh_ros_echo(ros_topic_command)
    # log.info(ros_put)
