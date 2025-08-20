import random
import string
from datetime import datetime, timedelta

from sympy.physics.units import minute

from util.logger_util import LoggerUtil

log = LoggerUtil()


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


def get_fun_random_str(length=10):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


def get_fun_random_num(length=5):
    return random.randint(10 ** (length - 1), 10 ** length - 1)

def get_fun_date_num():
    now = datetime.now()
    month = now.month
    day = now.day
    hour = now.hour
    minut = now.minute
    format_num = f"auto_{month}{day}{hour}{minut}"
    return format_num

def get_fun_date_onum():
    now = datetime.now()
    month = now.month
    day = now.day
    hour = now.hour
    minut = now.minute
    format_num = f"{month}{day}{hour}{minut}"
    return format_num


if __name__ == '__main__':
    log.info(get_fun_random_num(6))
    log.info(get_fun_random_str(7))
    log.info(get_fun_date_num())
    log.info(get_fun_date_onum())
    log.info(get_fun_time_format(-8, '08:05:00', for_mat='%Y-%m-%d %H:%M:%S'))
    json_data = {
        "date_time": "get_fun_time_format(for_mat='%Y-%m-%d %H:%M:%S')",
        "test": "sss"
    }
    k = "date_time"
    if json_data.keys().__contains__(k):
        log.info(eval(json_data[k]))
