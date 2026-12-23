import time

import glfw
import win32con
import win32gui
from imgui_bundle import imgui
from imgui_bundle.python_backends.glfw_backend import GlfwRenderer
from OpenGL.GL import GL_COLOR_BUFFER_BIT, GL_TRUE, glClear, glClearColor

import config


class Overlay:
    def __init__(self, render_callback):
        self.render_callback = render_callback
        self.running = True
        self.window = None
        self.impl = None

    def start(self):
        if not glfw.init():
            print("Ошибка инициализации GLFW")
            return

        glfw.window_hint(glfw.TRANSPARENT_FRAMEBUFFER, glfw.TRUE)
        glfw.window_hint(glfw.RESIZABLE, glfw.FALSE)
        glfw.window_hint(glfw.FLOATING, glfw.TRUE)

        self.window = glfw.create_window(config.WINDOW_WIDTH, config.WINDOW_HEIGHT, "CS2 Overlay", None, None)
        if not self.window:
            print("Ошибка создания окна")
            glfw.terminate()
            return

        hwnd = glfw.get_win32_window(self.window)
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
        style &= ~(win32con.WS_CAPTION | win32con.WS_THICKFRAME | win32con.WS_SYSMENU)
        win32gui.SetWindowLong(hwnd, win32con.GWL_STYLE, style)

        ex_style = (
            win32con.WS_EX_TRANSPARENT
            | win32con.WS_EX_LAYERED
            | win32con.WS_EX_TOPMOST
            | win32con.WS_EX_TOOLWINDOW
        )
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style)
        win32gui.SetLayeredWindowAttributes(hwnd, 0, 0, win32con.LWA_ALPHA)
        win32gui.SetWindowPos(
            hwnd,
            win32con.HWND_TOPMOST,
            0,
            0,
            config.WINDOW_WIDTH,
            config.WINDOW_HEIGHT,
            win32con.SWP_SHOWWINDOW,
        )

        glfw.make_context_current(self.window)
        imgui.create_context()
        self.impl = GlfwRenderer(self.window)

        print("Оверлей запущен!")
        self.loop()
        self.impl.shutdown()
        glfw.terminate()
        print("Оверлей закрыт")

    def loop(self):
        while not glfw.window_should_close(self.window) and self.running:
            glfw.poll_events()

            if glfw.get_key(self.window, glfw.KEY_F2) == glfw.PRESS:
                self.running = False
                break

            imgui.new_frame()
            imgui.set_next_window_size(imgui.ImVec2(float(config.WINDOW_WIDTH), float(config.WINDOW_HEIGHT)))
            imgui.set_next_window_pos(imgui.ImVec2(0, 0))

            flags = (
                imgui.WindowFlags_.no_title_bar
                | imgui.WindowFlags_.no_resize
                | imgui.WindowFlags_.no_move
                | imgui.WindowFlags_.no_scrollbar
                | imgui.WindowFlags_.no_collapse
                | imgui.WindowFlags_.no_background
                | imgui.WindowFlags_.no_bring_to_front_on_focus
                | imgui.WindowFlags_.no_focus_on_appearing
            )

            imgui.begin("overlay", None, flags)
            self.render_callback(imgui.get_window_draw_list())
            imgui.end()

            imgui.render()
            glClearColor(0, 0, 0, 0)
            glClear(GL_COLOR_BUFFER_BIT)
            self.impl.render(imgui.get_draw_data())
            glfw.swap_buffers(self.window)
            time.sleep(0.001)
