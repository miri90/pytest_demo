import os


def get_obj_pat(subdir):
    return os.path.dirname(__file__).replace('\\', '/').split('BN_Project')[0] + "BN_Project/" + subdir