import os


def count_lines(directory):
    total_lines = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                with open(file_path, "r", encoding='utf-8') as f:
                    lines = f.readlines()
                    total_lines += len(lines)
    return total_lines


def get_obj_pat():
    return os.path.dirname(__file__).split('XZ_Project')[0] + "XZ_Project"


if __name__ == '__main__':
    child_directory = ""
    f_directory = os.path.join(get_obj_pat(), child_directory)
    print(f_directory)
    line_count = count_lines(f_directory)
    print("Total lines of code:", line_count)
