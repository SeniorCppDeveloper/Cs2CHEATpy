import time

import pymem
import pymem.process
from imgui_bundle import imgui

import config


def w2s(mtx, posx, posy, posz, width, height):
    screen_w = mtx[12] * posx + mtx[13] * posy + mtx[14] * posz + mtx[15]
    if screen_w > 0.001:
        screen_x = mtx[0] * posx + mtx[1] * posy + mtx[2] * posz + mtx[3]
        screen_y = mtx[4] * posx + mtx[5] * posy + mtx[6] * posz + mtx[7]
        cam_x = width / 2
        cam_y = height / 2
        x = cam_x + (cam_x * screen_x / screen_w)
        y = cam_y - (cam_y * screen_y / screen_w)
        return [int(x), int(y)]
    return None


class Game:
    def __init__(self):
        self.pm = None
        self.client = 0

    def connect(self):
        while True:
            try:
                self.pm = pymem.Pymem("cs2.exe")
                module = pymem.process.module_from_name(self.pm.process_handle, "client.dll")
                if module:
                    self.client = module.lpBaseOfDll
                    print(f"Подключено к CS2! PID: {self.pm.process_id}")
                    print(f"client.dll: {hex(self.client)}")
                    return
            except pymem.exception.ProcessNotFound:
                print("CS2 не найдена, ожидаем...")
            except Exception as e:
                print(f"Ошибка: {e}")
            time.sleep(2)

    def esp(self, draw_list):
        try:
            view_matrix = [self.pm.read_float(self.client + config.dwViewMatrix + i * 4) for i in range(16)]

            try:
                local_player = self.pm.read_longlong(self.client + config.dwLocalPlayerPawn)
                if not local_player:
                    return
                local_team = self.pm.read_int(local_player + config.m_iTeamNum)
            except Exception:
                return

            entity_list = self.pm.read_longlong(self.client + config.dwEntityList)
            if not entity_list:
                return

            players_drawn = 0
            for i in range(1, 65):
                try:
                    list_entry = self.pm.read_longlong(entity_list + (8 * (i & 0x7FFF) >> 9) + 16)
                    if not list_entry:
                        continue

                    entity_controller = self.pm.read_longlong(list_entry + 120 * (i & 0x1FF))
                    if not entity_controller:
                        continue

                    pawn_handle = self.pm.read_longlong(entity_controller + config.m_hPlayerPawn)
                    if not pawn_handle or pawn_handle == -1:
                        continue

                    list_entry2 = self.pm.read_longlong(
                        entity_list + (8 * ((pawn_handle & 0x7FFF) >> 9) + 16)
                    )
                    if not list_entry2:
                        continue

                    entity_pawn = self.pm.read_longlong(list_entry2 + 120 * (pawn_handle & 0x1FF))
                    if not entity_pawn or entity_pawn == local_player:
                        continue

                    if self.pm.read_int(entity_pawn + config.m_lifeState) != 256:
                        continue
                    if self.pm.read_int(entity_pawn + config.m_iTeamNum) == local_team:
                        continue

                    game_scene = self.pm.read_longlong(entity_pawn + config.m_pGameSceneNode)
                    if not game_scene:
                        continue

                    bone_matrix = self.pm.read_longlong(game_scene + config.m_modelState + 0x80)
                    if not bone_matrix:
                        continue

                    head_x = self.pm.read_float(bone_matrix + 6 * 0x20)
                    head_y = self.pm.read_float(bone_matrix + 6 * 0x20 + 0x4)
                    head_z = self.pm.read_float(bone_matrix + 6 * 0x20 + 0x8) + 8
                    leg_z = self.pm.read_float(bone_matrix + 28 * 0x20 + 0x8)

                    head = w2s(view_matrix, head_x, head_y, head_z, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
                    leg = w2s(view_matrix, head_x, head_y, leg_z, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
                    if not head or not leg:
                        continue

                    height = abs(head[1] - leg[1])
                    width = height // 2
                    left = head[0] - width // 2
                    right = head[0] + width // 2
                    top = head[1]
                    bottom = leg[1]

                    color = imgui.get_color_u32_rgba(1, 0, 0, 1)
                    draw_list.add_line(left, bottom, right, bottom, color, 2.0)
                    draw_list.add_line(left, bottom, left, top, color, 2.0)
                    draw_list.add_line(right, bottom, right, top, color, 2.0)
                    draw_list.add_line(left, top, right, top, color, 2.0)

                    health = self.pm.read_int(entity_pawn + config.m_iHealth)
                    if health > 0:
                        hp_color = imgui.get_color_u32_rgba(0, 1, 0, 1)
                        draw_list.add_text(left - 30, top - 5, hp_color, f"HP: {health}")

                    players_drawn += 1
                except Exception:
                    continue

            draw_list.add_text(
                10, 30, imgui.get_color_u32_rgba(1, 1, 0, 1), f"Players found: {players_drawn}"
            )
        except Exception:
            pass
