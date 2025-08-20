import random
import string
from datetime import datetime, timedelta
from util.ForRunShell import SSH_Shell
from util.logger_util import LoggerUtil

log = LoggerUtil()

class Get_Fun_Data:
    @staticmethod
    def get_fun_time_format(del_days=0, at_hm=None, for_mat='%Y-%m-%d %H:%M:%S'):
        today = datetime.now() + timedelta(days=del_days)
        try:
            if at_hm is None:
                return today.strftime(for_mat)
            else:
                re_clock = datetime.combine(today.date(), datetime.strptime(at_hm, '%H:%M:%S').time())
                return re_clock.strftime(for_mat)
        except Exception as err:
            log.error(
                f"时间值入参错误，请按照'00:00:00'格式填写具体时间入参或直接不填，临时返回指定日期的零点时间，报错如下{err}"
            )
            return today.strftime(for_mat)

    @staticmethod
    def get_fun_random_str(length=10):
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

    @staticmethod
    def get_fun_random_num(length=5):
        return random.randint(10 ** (length - 1), 10 ** length - 1)

    @staticmethod
    def get_fun_date_num(in_dat = None):
        if in_dat is None:
            in_dat = "auto_"
        now = datetime.now()
        month = now.month
        day = now.day
        hour = now.hour
        minut = now.minute
        format_num = f"{in_dat}{month}{day}{hour}{minut}"
        return format_num

    @staticmethod
    def get_fun_date_onum():
        now = datetime.now()
        month = now.month
        day = now.day
        hour = now.hour
        minut = now.minute
        format_num = f"{month}{day}{hour}{minut}"
        return format_num

    @staticmethod
    def get_fun_path_id(path_sql):
        r_path_id = SSH_Shell().ssh_sql(path_sql)
        return list(map(int, r_path_id.split("\n")))

if __name__ == '__main__':
    # log.info(get_fun_random_num(6))
    # log.info(get_fun_random_str(7))
    # log.info(get_fun_date_num())
    # log.info(get_fun_date_onum())
    # log.info(get_fun_time_format(-8, '08:05:00', for_mat='%Y-%m-%d %H:%M:%S'))
    # json_data = {
    #     "date_time": "get_fun_time_format(for_mat='%Y-%m-%d %H:%M:%S')",
    #     "test": "sss"
    # }
    # k = "date_time"
    # if json_data.keys().__contains__(k):
    #     log.info(eval(json_data[k]))
    path_id=Get_Fun_Data().get_fun_path_id("select id from path where map_id=(select id from map where name ='预置地图_pre');")
    log.debug(path_id)
    fun_nv=["get_fun_path_id(\"select id from path where map_id=(select id from map where name ='预置地图_pre');\")"]
    path = eval(f"Get_Fun_Data().{fun_nv[0]}")
    log.debug(path)