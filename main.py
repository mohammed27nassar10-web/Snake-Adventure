from kivy.config import Config
Config.set("graphics", "orientation", "portrait")
Config.set("graphics", "resizable", "1")

import random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.storage.jsonstore import JsonStore
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle, Line, RoundedRectangle
from kivy.metrics import dp, sp

Window.clearcolor = (0.025, 0.035, 0.045, 1)

class SnakeBoard(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cols = 20
        self.rows = 28
        self.snake = []
        self.food = (10, 14)
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.running = False
        self.game_over = False
        self.tick = 0.16
        self.store = JsonStore("snake_data.json")
        self.best = self.store.get("scores")["best"] if self.store.exists("scores") else 0
        self.bind(pos=self.draw, size=self.draw)
        self.reset()
        self.event = Clock.schedule_interval(self.update, self.tick)

    def reset(self):
        self.snake = [(self.cols // 2, self.rows // 2),
                      (self.cols // 2 - 1, self.rows // 2),
                      (self.cols // 2 - 2, self.rows // 2)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = self.new_food()
        self.score = 0
        self.tick = 0.16
        self.running = False
        self.game_over = False
        self.draw()

    def new_food(self):
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in self.snake]
        return random.choice(free) if free else (0, 0)

    def change_direction(self, direction):
        if direction == (-self.direction[0], -self.direction[1]):
            return
        self.next_direction = direction

    def update(self, dt):
        if not self.running or self.game_over:
            return
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        new_head = (hx + self.direction[0], hy + self.direction[1])
        eating = new_head == self.food
        body = self.snake if eating else self.snake[:-1]
        if (new_head[0] < 0 or new_head[0] >= self.cols or
            new_head[1] < 0 or new_head[1] >= self.rows or
            new_head in body):
            self.game_over = True
            self.running = False
            self.draw()
            self.parent.update_status()
            return
        self.snake.insert(0, new_head)
        if eating:
            self.score += 10
            self.food = self.new_food()
            self.tick = max(0.075, self.tick * 0.97)
            self.event.cancel()
            self.event = Clock.schedule_interval(self.update, self.tick)
            if self.score > self.best:
                self.best = self.score
                self.store.put("scores", best=self.best)
            self.parent.update_status()
        else:
            self.snake.pop()
        self.draw()

    def draw(self, *args):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0:
            return
        cell = min(self.width / self.cols, self.height / self.rows)
        board_w, board_h = cell * self.cols, cell * self.rows
        ox = self.x + (self.width - board_w) / 2
        oy = self.y + (self.height - board_h) / 2

        with self.canvas:
            Color(0.025, 0.035, 0.045, 1)
            Rectangle(pos=self.pos, size=self.size)
            Color(0.08, 0.12, 0.14, 1)
            for x in range(self.cols + 1):
                Line(points=[ox + x*cell, oy, ox + x*cell, oy + board_h], width=0.45)
            for y in range(self.rows + 1):
                Line(points=[ox, oy + y*cell, ox + board_w, oy + y*cell], width=0.45)

            fx, fy = self.food
            Color(1, 0.25, 0.28, 1)
            RoundedRectangle(pos=(ox + fx*cell + cell*.12, oy + fy*cell + cell*.12),
                             size=(cell*.76, cell*.76), radius=[cell*.25])

            for i, (sx, sy) in enumerate(self.snake):
                if i == 0:
                    Color(0.25, 1, 0.48, 1)
                else:
                    Color(0.05, max(0.35, 0.72 - i*0.008), 0.25, 1)
                RoundedRectangle(pos=(ox + sx*cell + cell*.06, oy + sy*cell + cell*.06),
                                 size=(cell*.88, cell*.88), radius=[cell*.22])

            if not self.running:
                Color(0, 0, 0, 0.42)
                Rectangle(pos=self.pos, size=self.size)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            return True
        return super().on_touch_down(touch)


class SnakeApp(App):
    def build(self):
        self.title = "Snake Adventure"
        base = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))

        header = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(8))
        self.title_label = Label(text="[b]SNAKE[/b] [color=44ff80]ADVENTURE[/color]",
                                 markup=True, font_size=sp(22), halign="left")
        self.score_label = Label(text="SCORE  0", font_size=sp(16), bold=True,
                                 color=(0.35, 1, 0.55, 1), size_hint_x=.55)
        header.add_widget(self.title_label)
        header.add_widget(self.score_label)
        base.add_widget(header)

        self.board = SnakeBoard()
        base.add_widget(self.board)

        self.status = Label(text="Tap START to play", size_hint_y=None,
                            height=dp(30), font_size=sp(15),
                            color=(0.75, 0.85, 0.8, 1))
        base.add_widget(self.status)

        controls = BoxLayout(orientation="vertical", size_hint_y=None,
                             height=dp(156), spacing=dp(5), padding=[dp(35), 0])
        row1 = BoxLayout(spacing=dp(8))
        row2 = BoxLayout(spacing=dp(8))
        self.add_control(row1, "▲", (0, 1))
        self.add_control(row2, "◀", (-1, 0))
        self.add_control(row2, "▼", (0, -1))
        self.add_control(row2, "▶", (1, 0))
        controls.add_widget(row1)
        controls.add_widget(row2)
        base.add_widget(controls)

        footer = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.start_button = Button(text="START", bold=True, font_size=sp(16),
                                   background_normal="", background_color=(0.12, .72, .32, 1))
        self.start_button.bind(on_release=self.start_or_restart)
        footer.add_widget(self.start_button)
        restart = Button(text="RESTART", bold=True, font_size=sp(16),
                         background_normal="", background_color=(.15, .2, .23, 1))
        restart.bind(on_release=lambda *_: self.restart())
        footer.add_widget(restart)
        base.add_widget(footer)
        self.update_status()
        return base

    def add_control(self, row, label, direction):
        btn = Button(text=label, font_size=sp(25), bold=True,
                     background_normal="", background_color=(.10, .19, .17, 1))
        btn.bind(on_release=lambda *_: self.board.change_direction(direction))
        row.add_widget(btn)

    def start_or_restart(self, *_):
        if self.board.game_over:
            self.restart()
        self.board.running = True
        self.board.game_over = False
        self.start_button.text = "PLAYING"
        self.status.text = "Good luck! Avoid the walls and your tail."

    def restart(self):
        self.board.reset()
        self.board.running = True
        self.start_button.text = "PLAYING"
        self.update_status()

    def update_status(self):
        self.score_label.text = f"SCORE  {self.board.score}   BEST  {self.board.best}"
        if self.board.game_over:
            self.status.text = "GAME OVER — Tap START or RESTART"
            self.start_button.text = "PLAY AGAIN"
        elif not self.board.running:
            self.status.text = "Tap START to play"

if __name__ == "__main__":
    SnakeApp().run()
