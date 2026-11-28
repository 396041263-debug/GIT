"""A tiny, dependency-free Windows desktop companion."""

import argparse
import math
import random
import time
import tkinter as tk


class DesktopPet:
    WIDTH, HEIGHT = 240, 250
    TRANSPARENT = "#ff00ff"

    def __init__(self, root):
        self.root = root
        root.title("团团 · 桌面小宠物")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.configure(bg=self.TRANSPARENT)
        # Windows uses this exact color as a transparent window mask.
        root.wm_attributes("-transparentcolor", self.TRANSPARENT)
        self.canvas = tk.Canvas(root, width=self.WIDTH, height=self.HEIGHT,
                                bg=self.TRANSPARENT, highlightthickness=0)
        self.canvas.pack()
        self.x = float(root.winfo_screenwidth() - self.WIDTH - 70)
        self.y = float(root.winfo_screenheight() - self.HEIGHT - 90)
        self.mode = "idle"
        self.wandering = False
        self.direction = -1
        self.drag = None
        self.moved = False
        self.started = time.monotonic()
        self.message = "你好呀，我是团团！"
        self.message_until = self.started + 5
        self.next_blink = self.started + 2
        self.blink_until = 0
        self.next_turn = self.started + 4
        self.frame_job = None
        self.menu = tk.Menu(root, tearoff=False, font=("Microsoft YaHei UI", 10))
        self.menu.add_command(label="摸摸团团", command=self.pet)
        self.menu.add_command(label="自由散步 / 原地陪伴", command=self.toggle_walk)
        self.menu.add_command(label="睡觉 / 叫醒", command=self.toggle_sleep)
        self.menu.add_separator()
        self.menu.add_command(label="回到屏幕右下角", command=self.reset_position)
        self.menu.add_command(label="退出团团", command=self.close)
        self.canvas.bind("<ButtonPress-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.move)
        self.canvas.bind("<ButtonRelease-1>", self.release)
        self.canvas.bind("<Double-Button-1>", lambda event: self.pet())
        self.canvas.bind("<Button-3>", self.popup)
        root.bind("<Escape>", lambda event: self.close())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.tick()

    def say(self, message, seconds=3):
        self.message = message
        self.message_until = time.monotonic() + seconds

    def pet(self):
        if self.mode == "sleep":
            self.mode = "idle"
        self.say(random.choice(["呼噜呼噜～", "今天也要开心呀！", "喜欢和你待在一起 ♡", "写累了就伸个懒腰吧～"]))

    def toggle_walk(self):
        self.wandering = not self.wandering
        self.mode = "idle"
        self.say("出发！巡视桌面～" if self.wandering else "乖乖陪着你。")

    def toggle_sleep(self):
        self.mode = "idle" if self.mode == "sleep" else "sleep"
        self.say("睡醒啦！" if self.mode == "idle" else "晚安，做个好梦～")

    def reset_position(self):
        self.x = float(self.root.winfo_screenwidth() - self.WIDTH - 70)
        self.y = float(self.root.winfo_screenheight() - self.HEIGHT - 90)

    def press(self, event):
        self.drag = (event.x_root, event.y_root, self.x, self.y)
        self.moved = False

    def move(self, event):
        if self.drag:
            px, py, x, y = self.drag
            dx, dy = event.x_root - px, event.y_root - py
            if abs(dx) + abs(dy) > 4:
                self.moved = True
            self.x, self.y = x + dx, y + dy

    def release(self, event):
        if self.drag and not self.moved:
            self.pet()
        self.drag = None

    def popup(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def draw(self, now):
        c = self.canvas
        c.delete("all")
        t = now - self.started
        sleeping = self.mode == "sleep"
        bob = math.sin(t * (7 if self.wandering and not sleeping else 2.5)) * 2
        ink, cream, orange = "#684635", "#FFF1D9", "#EEB46E"

        def oval(box, fill, outline=ink, width=3):
            x1, y1, x2, y2 = box
            return c.create_oval(x1, y1 + bob, x2, y2 + bob, fill=fill,
                                 outline=outline, width=width)

        def line(points, **kw):
            shifted = [v + bob if i % 2 else v for i, v in enumerate(points)]
            c.create_line(*shifted, fill=ink, width=3, capstyle="round", smooth=True, **kw)

        # All artwork is drawn in code, so no external image files are needed.
        oval((57, 216, 190, 229), "#D8CFC5", "", 0)
        c.create_line(176, 194 + bob, 211, 183 + bob, 207, 157 + bob,
                      fill=ink, width=19, smooth=True, capstyle="round")
        c.create_line(176, 194 + bob, 211, 183 + bob, 207, 157 + bob,
                      fill=orange, width=13, smooth=True, capstyle="round")
        oval((69, 139, 174, 221), orange)
        oval((92, 161, 154, 218), cream, "", 0)
        oval((65, 203, 111, 225), cream)
        oval((139, 203, 182, 225), cream)
        for points in [(58, 111, 56, 64, 95, 85), (145, 85, 183, 64, 181, 115)]:
            c.create_polygon(*[v + bob if i % 2 else v for i, v in enumerate(points)],
                             fill=orange, outline=ink, width=3, joinstyle="round")
        for points in [(64, 93, 63, 76, 80, 88), (159, 88, 176, 76, 175, 97)]:
            c.create_polygon(*[v + bob if i % 2 else v for i, v in enumerate(points)],
                             fill="#E9A4A0", outline="")
        oval((49, 82, 191, 178), cream)
        line([106, 86, 109, 99])
        line([120, 84, 120, 101])
        line([134, 86, 131, 99])
        closed = sleeping or now < self.blink_until
        if closed:
            line([78, 126, 87, 130, 96, 126])
            line([145, 126, 154, 130, 163, 126])
        else:
            oval((82, 116, 94, 132), ink, "", 0)
            oval((146, 116, 158, 132), ink, "", 0)
            oval((84, 117, 88, 121), "white", "", 0)
            oval((148, 117, 152, 121), "white", "", 0)
        oval((63, 135, 85, 146), "#F4BBB1", "", 0)
        oval((155, 135, 177, 146), "#F4BBB1", "", 0)
        c.create_polygon(114, 137 + bob, 126, 137 + bob, 120, 143 + bob,
                         fill="#C57C70", outline="")
        line([120, 143, 115, 149, 109, 146])
        line([120, 143, 125, 149, 131, 146])
        for yy in (137, 149):
            line([54, yy, 72, yy + 2])
            line([168, yy + 2, 186, yy])
        # A small teal collar and golden bell.
        c.create_line(88, 177 + bob, 120, 185 + bob, 153, 177 + bob,
                      fill="#6EAFA3", width=7, smooth=True, capstyle="round")
        oval((114, 179, 127, 192), "#E9BE58", ink, 1)
        if sleeping:
            c.create_text(200, 83 + math.sin(t) * 4, text="z Z", fill=ink,
                          font=("Segoe UI", 16, "bold"))
        if now < self.message_until:
            c.create_rectangle(9, 8, 231, 48, fill="#FFF9EE", outline="#DFCAB5", width=1)
            c.create_polygon(110, 48, 120, 58, 129, 48, fill="#FFF9EE", outline="")
            c.create_text(120, 28, text=self.message, fill=ink,
                          font=("Microsoft YaHei UI", 10), width=214)

    def tick(self):
        now = time.monotonic()
        if now >= self.next_blink:
            self.blink_until = now + 0.16
            self.next_blink = now + random.uniform(2.5, 5)
        if self.wandering and self.mode != "sleep" and not self.drag:
            self.x += self.direction * 0.8
            if now >= self.next_turn:
                self.direction = random.choice([-1, 1])
                self.next_turn = now + random.uniform(3, 8)
        max_x = max(0, self.root.winfo_screenwidth() - self.WIDTH)
        max_y = max(0, self.root.winfo_screenheight() - self.HEIGHT)
        if self.x <= 0 or self.x >= max_x:
            self.direction *= -1
        self.x = min(max(self.x, 0), max_x)
        self.y = min(max(self.y, 0), max_y)
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}+{int(self.x)}+{int(self.y)}")
        self.draw(now)
        self.frame_job = self.root.after(33, self.tick)

    def close(self):
        if self.frame_job:
            self.root.after_cancel(self.frame_job)
            self.frame_job = None
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description="团团桌面小宠物")
    parser.add_argument("--smoke-test", action="store_true", help="检查窗口和所有动画状态后退出")
    args = parser.parse_args()
    root = tk.Tk()
    app = DesktopPet(root)
    if args.smoke_test:
        errors = []

        def report_error(*error):
            errors.append(error)

        root.report_callback_exception = report_error

        def check():
            app.pet()
            app.toggle_walk()
            assert app.wandering
            app.draw(time.monotonic())
            app.toggle_sleep()
            assert app.mode == "sleep"
            app.draw(time.monotonic())
            app.toggle_sleep()
            assert app.mode == "idle"
            app.reset_position()
            assert app.canvas.find_all()
            app.close()

        root.after(250, check)
        root.after(3000, app.close)
        root.mainloop()
        if errors:
            raise RuntimeError(errors)
        print("PASS: window, drawing, petting, walking, sleeping, waking, shutdown")
    else:
        root.mainloop()


if __name__ == "__main__":
    main()
