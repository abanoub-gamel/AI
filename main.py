import tkinter as tk
import heapq
import random
from tkinter import messagebox


# ================= A* Algorithm =================

def heuristic(a, b):
    """Estimate distance between two points"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(grid, start, end):
    """Find shortest path using A* Algorithm"""

    pq = []
    heapq.heappush(pq, (0, start, [start]))

    visited = set()

    while pq:

        cost, current, path = heapq.heappop(pq)

        if current == end:
            return path

        if current in visited:
            continue

        visited.add(current)

        x, y = current

        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:

            nx, ny = x + dx, y + dy

            if 0 <= nx < len(grid) and 0 <= ny < len(grid[0]):

                if grid[nx][ny] == 0:

                    new_cost = cost + 1 + heuristic((nx, ny), end)

                    heapq.heappush(
                        pq,
                        (
                            new_cost,
                            (nx, ny),
                            path + [(nx, ny)]
                        )
                    )

    return None


# ================= GAME GUI =================

class MazeGame:

    def __init__(self, root):

        self.root = root

        self.root.title("AI Maze Adventure - Human vs AI")

        self.root.geometry("700x650")

        self.root.configure(bg="#0f0f0f")

        self.size = 12
        self.cell = 35
        self.speed = 80

        # Colors
        self.bg = "#0f0f0f"
        self.wall = "#2f2f2f"
        self.player_color = "#ffffff"
        self.end_color = "#ff3333"
        self.ai_color = "#00ff6a"

        # Canvas
        self.canvas = tk.Canvas(
            root,
            width=self.size * self.cell,
            height=self.size * self.cell,
            bg=self.bg,
            highlightthickness=0
        )

        self.canvas.pack(pady=20)

        # Info Panel
        self.info = tk.Label(
            root,
            fg="white",
            bg=self.bg,
            font=("Arial", 12)
        )

        self.info.pack()

        # Buttons Frame
        btn_frame = tk.Frame(root, bg=self.bg)

        btn_frame.pack(pady=10)

        # Solve AI Button
        tk.Button(
            btn_frame,
            text="🧠 Solve AI",
            command=self.solve_ai,
            bg="#222",
            fg="white",
            width=14
        ).pack(side="left", padx=10)

        # New Mission Button
        tk.Button(
            btn_frame,
            text="🔄 New Mission",
            command=self.new_game,
            bg="#222",
            fg="white",
            width=14
        ).pack(side="left", padx=10)

        # Keyboard Controls
        root.bind("<Up>", lambda e: self.move(-1, 0))
        root.bind("<Down>", lambda e: self.move(1, 0))
        root.bind("<Left>", lambda e: self.move(0, -1))
        root.bind("<Right>", lambda e: self.move(0, 1))

        self.new_game()

    # ================= GAME LOGIC =================

    def new_game(self):

        self.grid = [
            [
                0 if random.random() > 0.25 else 1
                for _ in range(self.size)
            ]
            for _ in range(self.size)
        ]

        self.start = (0, 0)

        self.end = (self.size - 1, self.size - 1)

        # Ensure start and end are not walls
        self.grid[0][0] = 0

        self.grid[self.end[0]][self.end[1]] = 0

        self.player = self.start

        self.player_steps = 0

        self.ai_steps = None

        self.lives = 3

        self.game_over = False

        self.update_info()

        self.draw()

    def update_info(self):

        ai_text = self.ai_steps if self.ai_steps is not None else "-"

        self.info.config(
            text=(
                f"Lives: {self.lives}    "
                f"Player: {self.player_steps}    "
                f"AI: {ai_text}"
            )
        )

    def draw(self, ai_path=None):

        if ai_path is None:
            ai_path = []

        self.canvas.delete("all")

        for i in range(self.size):

            for j in range(self.size):

                color = self.bg

                # Wall
                if self.grid[i][j] == 1:
                    color = self.wall

                # AI Path
                if (i, j) in ai_path:
                    color = self.ai_color

                # Player
                if (i, j) == self.player:
                    color = self.player_color

                # End Point
                if (i, j) == self.end:
                    color = self.end_color

                self.canvas.create_rectangle(
                    j * self.cell,
                    i * self.cell,
                    j * self.cell + self.cell,
                    i * self.cell + self.cell,
                    fill=color,
                    outline="#000"
                )

    def move(self, dx, dy):

        if self.game_over:
            return

        x, y = self.player

        nx, ny = x + dx, y + dy

        # Check boundaries
        if 0 <= nx < self.size and 0 <= ny < self.size:

            # Empty cell
            if self.grid[nx][ny] == 0:

                self.player = (nx, ny)

                self.player_steps += 1

            else:
                self.lives -= 1

        self.update_info()

        self.draw()

        # Lose condition
        if self.lives <= 0:

            self.game_over = True

            messagebox.showinfo(
                "Mission Failed",
                "You lost all lives!"
            )

            self.new_game()

            return

        # Win condition
        if self.player == self.end:

            self.finish_game()

    def solve_ai(self):

        path = a_star(
            self.grid,
            self.start,
            self.end
        )

        if not path:

            messagebox.showinfo(
                "AI",
                "No path found!"
            )

            return

        self.ai_steps = len(path) - 1

        self.update_info()

        self.animate_ai(path.copy())

    def animate_ai(self, path):

        if not path or self.game_over:
            return

        path.pop(0)

        self.draw(path)

        self.root.after(
            self.speed,
            lambda: self.animate_ai(path)
        )

    def finish_game(self):

        self.game_over = True

        if self.ai_steps is None:

            messagebox.showinfo(
                "Mission",
                "You reached the exit!\nNow challenge the AI."
            )

            self.game_over = False

            return

        # Compare Player and AI
        if self.player_steps < self.ai_steps:

            messagebox.showinfo(
                "Mission Complete",
                (
                    f"HUMAN WINS!\n\n"
                    f"Player: {self.player_steps} steps\n"
                    f"AI: {self.ai_steps} steps"
                )
            )

        elif self.player_steps > self.ai_steps:

            messagebox.showinfo(
                "Mission Complete",
                (
                    f"AI WINS!\n\n"
                    f"Player: {self.player_steps} steps\n"
                    f"AI: {self.ai_steps} steps"
                )
            )

        else:

            messagebox.showinfo(
                "Mission Complete",
                (
                    f"DRAW!\n\n"
                    f"Both: {self.player_steps} steps"
                )
            )


# ================= RUN GAME =================

root = tk.Tk()

game = MazeGame(root)

root.mainloop()