import requests

def get_bootstrap_icons():
    url = "https://raw.githubusercontent.com/twbs/icons/main/font/bootstrap-icons.json"
    response = requests.get(url)
    icons = response.json()
    return [(name, name) for name in sorted(icons.keys())]


ICONS = get_bootstrap_icons()


def get_file_icons():
    url = "https://raw.githubusercontent.com/twbs/icons/main/font/bootstrap-icons.json"
    response = requests.get(url)
    icons = response.json()
    return [(name, name) for name in sorted(icons.keys()) if "file" in name]

FILE_ICONS = get_file_icons()



