import json
import os

import requests

WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080


def _load(name, url):
    path = os.path.join(os.path.dirname(__file__), name)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    data = requests.get(url).json()
    with open(path, "w") as f:
        json.dump(data, f)
    return data


offsets = _load(
    "offsets.json",
    "https://raw.githubusercontent.com/a2x/cs2-dumper/main/output/offsets.json",
)
client_dll = _load(
    "client_dll.json",
    "https://raw.githubusercontent.com/a2x/cs2-dumper/main/output/client_dll.json",
)

dwEntityList = offsets["client.dll"]["dwEntityList"]
dwLocalPlayerPawn = offsets["client.dll"]["dwLocalPlayerPawn"]
dwViewMatrix = offsets["client.dll"]["dwViewMatrix"]

m_iTeamNum = client_dll["client.dll"]["classes"]["C_BaseEntity"]["fields"]["m_iTeamNum"]
m_lifeState = client_dll["client.dll"]["classes"]["C_BaseEntity"]["fields"]["m_lifeState"]
m_pGameSceneNode = client_dll["client.dll"]["classes"]["C_BaseEntity"]["fields"]["m_pGameSceneNode"]
m_modelState = client_dll["client.dll"]["classes"]["CSkeletonInstance"]["fields"]["m_modelState"]
m_hPlayerPawn = client_dll["client.dll"]["classes"]["CCSPlayerController"]["fields"]["m_hPlayerPawn"]
m_iHealth = client_dll["client.dll"]["classes"]["C_BaseEntity"]["fields"]["m_iHealth"]
