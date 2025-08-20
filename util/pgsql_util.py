import sqlite3
from util.logger_util import LoggerUtil

log = LoggerUtil()


class PgUtil:
    def __init__(self):
        self.conn = sqlite3.connect('D:/pyFile/XZ_Project/database/robot_sc80.db')
        self.cur = self.conn.cursor()

    # 查询数据库
    # 查询所有
    def query_all(self,sql_select_all):
        self.cur.execute(sql_select_all)
        fetchall = self.cur.fetchall()
        self.db_close()
        return fetchall

    def query_str(self, sql_select_all):
        try:
            self.cur.execute(sql_select_all)
            fetchall = self.cur.fetchall()
            sql_list = []
            for a_fc in fetchall:
                v_list = []
                for b in a_fc:
                    if isinstance(b, list):
                        for item in b:
                            v_list.append(item)
                    else:
                        v_list.append(b)
                sql_list.append(v_list)
            self.db_close()
            if len(sql_list) > 0:
                return sql_list
            else:
                return [["数据库查询为空"]]
        except Exception as e:
            log.error(f"sql执行失败，报错信息{e}")
            log.error(f"执行sql是{sql_select_all}")
            self.db_close()
            return [['sql执行失败，请检查']]

    # 关闭数据库
    def db_close(self):
        self.cur.close()
        self.conn.close()


if __name__ == '__main__':
    sql = "select id from map where name not like 'auto%' limit 1;"
    sql2 = ""
    a = PgUtil().query_str(sql)
    print(a)
