import json


class ChangeReport:
    # 将json文件的parameters都重置为空列表
    def reset_parameters(self, json_data):
        if isinstance(json_data, dict):
            if "parameters" in json_data:
                json_data["parameters"] = []

            for k, v in json_data.items():
                self.reset_parameters(v)

        elif isinstance(json_data, (list, dict)):
            for item in json_data:
                self.reset_parameters(item)

        return json_data

    # 去除title标题里的参数
    def chang_title(self, file_path):
        with open(file_path, 'rb') as f:
            params = json.load(f)
        self.reset_parameters(params)

        with open(file_path, 'w') as files:
            json.dump(params, files)


if __name__ == '__main__':
    file = rf"../repots/data/behaviors.json"
    ChangeReport().chang_title(file)
