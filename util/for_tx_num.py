import random
from util.logger_util import LoggerUtil
log = LoggerUtil()

def num_random():
    da = []
    for _i in range(30):
        n_a = random.randint(10, 70)
        n_b = random.randint(19, 39)
        print(f"{n_a} + {n_b} =")
        da.append(n_a + n_b)

    print(da)

num_random()