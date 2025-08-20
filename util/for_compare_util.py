from util.logger_util import LoggerUtil

log = LoggerUtil()


def for_compare_util(in_com, re_com, comparison_operator):
    if isinstance(in_com, list):
        if not check_list_types(in_com, type(in_com[0])):
            return f"{in_com},格式不正确，lst中所有入参数据类型必须相同，请检查"
    elif not isinstance(in_com, (int, float, str)):
        return f"{in_com},格式不正确，单独入参必须是int,float或str类型，请检查"
    try:
        comparison_fun = {
            "==": eq(in_com, re_com),
            "!=": ne(in_com, re_com),
            ">": gt(in_com, re_com),
            ">=": ge(in_com, re_com),
            "<": lt(in_com, re_com),
            "<=": le(in_com, re_com),
            "in": contains(in_com, re_com),
            "not in": not_contains(in_com, re_com),
            "included": included(in_com, re_com)

        }

        comparison_f = comparison_fun.get(comparison_operator)
        if comparison_f is None:
            return f"运算符：{comparison_operator},不在支持列表中，请联系管理员"
        return comparison_f
    except Exception as e:
        log.error(e)
        return "比较失败！请检查入参和返参数据类型是否一致"


def eq(in_a, in_b):
    if isinstance(in_a, list):
        return set(in_a) == set(in_b)
    else:
        for item in in_b:
            if in_a != item:
                return False
        return True


def ne(in_a, in_b):
    if isinstance(in_a, list):
        return not set(in_a) == set(in_b)
    else:
        for item in in_b:
            if in_a == item:
                return False
        return True


def gt(in_a, in_b):
    if isinstance(in_a, list):
        return min(in_a) > max(in_b)
    else:
        for item in in_b:
            if in_a <= item:
                return False
        return True


def ge(in_a, in_b):
    if isinstance(in_a, list):
        return min(in_a) >= max(in_b)
    else:
        for item in in_b:
            if in_a < item:
                return False
        return True


def lt(in_a, in_b):
    if isinstance(in_a, list):
        return max(in_a) < min(in_b)
    else:
        for item in in_b:
            if in_a >= item:
                return False
        return True


def le(in_a, in_b):
    if isinstance(in_a, list):
        return max(in_a) <= min(in_b)
    else:
        for item in in_b:
            if in_a > item:
                return False
        return True


def contains(in_a, in_b):
    if isinstance(in_a, list):
        for itme in in_a:
            if itme not in in_b:
                return False
        return True
    else:
        if in_a in in_b:
            return True
        return False


def not_contains(in_a, in_b):
    if isinstance(in_a, list):
        for itme in in_a:
            if itme in in_b:
                return False
        return True
    else:
        if in_a in in_b:
            return False
        return True


def included(in_a, in_b):
    if isinstance(in_a, list):
        for itme in in_b:
            if itme not in in_a:
                return False
        return True
    else:
        for itme in in_b:
            if itme != in_a:
                return False
        return True


def check_list_types(lst, expected_type):
    if isinstance(lst, list):
        for item in lst:
            if not isinstance(item, expected_type):
                return False
        return True
    else:
        return False


if __name__ == "__main__":
    a = ["35", "ss"]
    b = ["2023-12-13 12:00:00", "12333", "34"]
    log.info(for_compare_util(a, b, "=="))
    log.info(for_compare_util(a, b, "!="))
    log.info(for_compare_util(a, b, ">"))
    log.info(for_compare_util(a, b, ">="))
    log.info(for_compare_util(a, b, "<"))
    log.info(for_compare_util(a, b, "<="))
    log.info(for_compare_util(a, b, "in"))
    log.info(for_compare_util(a, b, "not in"))
    log.info(for_compare_util(a, b, "included"))
