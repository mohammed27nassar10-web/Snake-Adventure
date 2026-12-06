import os
import json
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Line
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label


Window.clearcolor = (0.025, 0.04, 0.08, 1)


class GameArea(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.cell = dp(20)
        self.snake = []
        self.food = (0, 0)
        self.direction = (1, 0)
        self.next_direction = (1, 0)

        self.score = 0
        self.speed = 0.18
        self.game_over = False
        self.started = False

        self.bind(size=self.draw, pos=self.draw)

        Clock.schedule_once(self.initialize, 0.5)

    def initialize(self, dt):
        self.reset_game()

    def dimensions(self):
        cols = max(8, int(self.width / self.cell))
        rows = max(8, int(self.height / self.cell))
        return cols, rows

    def reset_game(self):

        cols, rows = self.dimensions()

        x = cols // 2
        y = rows // 2

        self.snake = [
            (x, y),
            (x - 1, y),
            (x - 2, y)
        ]

        self.direction = (1, 0)
        self.next_direction = (1, 0)

        self.score = 0
        self.speed = 0.18
        self.game_over = False
        self.started = True

        self.spawn_food()

        if hasattr(self, "timer"):
            self.timer.cancel()

        self.timer = Clock.schedule_interval(
            self.update,
            self.speed
        )

        self.draw()
        self.app.update_score()

    def spawn_food(self):

        cols, rows = self.dimensions()

        available = [
            (x, y)
            for x in range(cols)
            for y in range(rows)
            if (x, y) not in self.snake
        ]

        if available:
            self.food = random.choice(available)

    def change_direction(self, direction):

        if self.game_over:
            return

        dx, dy = direction
        ox, oy = self.direction

        if dx == -ox and dy == -oy:
            return

        self.next_direction = direction

    def update(self, dt):

        if self.game_over or not self.started:
            return

        self.direction = self.next_direction

        dx, dy = self.direction

        head_x, head_y = self.snake[0]

        new_head = (
            head_x + dx,
            head_y + dy
        )

        cols, rows = self.dimensions()

        if (
            new_head[0] < 0 or
            new_head[0] >= cols or
            new_head[1] < 0 or
            new_head[1] >= rows
        ):
            self.end_game()
            return

        eating = new_head == self.food

        body = self.snake if eating else self.snake[:-1]

        if new_head in body:
            self.end_game()
            return

        self.snake.insert(0, new_head)

        if eating:

            self.score += 10

            self.speed = max(
                0.065,
                self.speed - 0.005
            )

            self.timer.cancel()

            self.timer = Clock.schedule_interval(
                self.update,
                self.speed
            )

            self.spawn_food()
            self.app.update_score()

        else:
            self.snake.pop()

        self.draw()

    def end_game(self):

        self.game_over = True
        self.app.save_best_score(self.score)
        self.app.show_game_over(self.score)

        self.draw()

    def draw(self, *args):

        if not self.started or self.width <= 0:
            return

        self.canvas.clear()

        cols, rows = self.dimensions()

        cell_w = self.width / cols
        cell_h = self.height / rows

        with self.canvas:

            Color(0.025, 0.045, 0.075, 1)

            Rectangle(
                pos=self.pos,
                size=self.size
            )

            # Grid

            Color(0.10, 0.15, 0.20, 0.55)

            for x in range(cols + 1):

                px = self.x + x * cell_w

                Line(
                    points=[
                        px, self.y,
                        px, self.top
                    ],
                    width=0.5
                )

            for y in range(rows + 1):

                py = self.y + y * cell_h

                Line(
                    points=[
                        self.x, py,
                        self.right, py
                    ],
                    width=0.5
                )

            # Food

            fx, fy = self.food

            Color(1, 0.20, 0.25, 1)

            Rectangle(
                pos=(
                    self.x + fx * cell_w + 2,
                    self.y + fy * cell_h + 2
                ),
                size=(
                    cell_w - 4,
                    cell_h - 4
                )
            )

            # Snake

            for i, (sx, sy) in enumerate(self.snake):

                if i == 0:
                    Color(0.20, 1, 0.40, 1)
                else:
                    Color(0.05, 0.65, 0.25, 1)

                Rectangle(
                    pos=(
                        self.x + sx * cell_w + 1,
                        self.y + sy * cell_h + 1
                    ),
                    size=(
                        cell_w - 2,
                        cell_h - 2
                    )
                )


class SnakeAdventure(App):

    def build(self):

        self.title = "Snake Adventure"

        self.best_score = 0

        self.load_best_score()

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        # Header

        header = BoxLayout(
            size_hint_y=None,
            height=dp(55)
        )

        title = Label(
            text="[b]SNAKE ADVENTURE[/b]",
            markup=True,
            font_size="22sp",
            color=(0.2, 1, 0.45, 1)
        )

        header.add_widget(title)

        root.add_widget(header)

        # Score panel

        scores = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        self.score_label = Label(
            text="SCORE: 0",
            font_size="17sp",
            color=(1, 1, 1, 1)
        )

        self.best_label = Label(
            text=f"BEST: {self.best_score}",
            font_size="17sp",
            color=(1, 0.8, 0.2, 1)
        )

        scores.add_widget(self.score_label)
        scores.add_widget(self.best_label)

        root.add_widget(scores)

        # Game area

        self.game = GameArea()

        root.add_widget(self.game)

        # Game message

        self.message = Label(
            text="Collect food and avoid obstacles!",
            size_hint_y=None,
            height=dp(35),
            font_size="14sp",
            color=(0.7, 0.8, 0.9, 1)
        )

        root.add_widget(self.message)

        # Controls

        controls = GridLayout(
            cols=3,
            rows=2,
            spacing=dp(7),
            size_hint_y=None,
            height=dp(105)
        )

        empty1 = Widget()
        empty2 = Widget()

        up = self.make_button("UP")
        left = self.make_button("LEFT")
        down = self.make_button("DOWN")
        right = self.make_button("RIGHT")

        up.bind(
            on_release=lambda x:
            self.game.change_direction((0, 1))
        )

        left.bind(
            on_release=lambda x:
            self.game.change_direction((-1, 0))
        )

        down.bind(
            on_release=lambda x:
            self.game.change_direction((0, -1))
        )

        right.bind(
            on_release=lambda x:
            self.game.change_direction((1, 0))
        )

        controls.add_widget(empty1)
        controls.add_widget(up)
        controls.add_widget(empty2)

        controls.add_widget(left)
        controls.add_widget(down)
        controls.add_widget(right)

        root.add_widget(controls)

        # Restart button

        restart = Button(
            text="RESTART GAME",
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=(0.05, 0.65, 0.3, 1),
            color=(1, 1, 1, 1),
            font_size="16sp"
        )

        restart.bind(
            on_release=lambda x: self.restart_game()
        )

        root.add_widget(restart)

        return root

    def make_button(self, text):

        return Button(
            text=text,
            font_size="14sp",
            background_normal="",
            background_color=(0.08, 0.22, 0.30, 1),
            color=(1, 1, 1, 1)
        )

    def update_score(self):

        self.score_label.text = (
            f"SCORE: {self.game.score}"
        )

        self.best_label.text = (
            f"BEST: {max(self.best_score, self.game.score)}"
        )

        self.message.text = "Keep going!"

    def restart_game(self):

        self.message.text = "New game started!"

        self.game.reset_game()

    def show_game_over(self, score):

        self.message.text = (
            f"GAME OVER! Final Score: {score}"
        )

    def load_best_score(self):

        path = os.path.join(
            self.user_data_dir,
            "snake_data.json"
        )

        try:

            with open(path, "r") as file:
                data = json.load(file)

                self.best_score = data.get(
                    "best_score", 0
                )

        except (FileNotFoundError, ValueError, OSError):
            self.best_score = 0

    def save_best_score(self, score):

        self.best_score = max(
            self.best_score,
            score
        )

        path = os.path.join(
            self.user_data_dir,
            "snake_data.json"
        )

        try:

            with open(path, "w") as file:

                json.dump(
                    {"best_score": self.best_score},
                    file
                )

            self.best_label.text = (
                f"BEST: {self.best_score}"
            )

        except OSError:
            pass


if __name__ == "__main__":
    SnakeAdventure().run()
