"""
DAA Maze Game - BFS solver + Tkinter GUI
Save as DAA.py and run: python DAA.py

What it does:
- Generates a random NxN maze (0 = wall, 1 = open).
- Ensures start (0,0) and goal (N-1,N-1) are open.
- Finds the shortest path using BFS (iterative).
- Visualizes maze and path in a Tkinter canvas.
"""

import tkinter as tk
import random
from collections import deque

# ---------- Config ----------
N = 20                 # maze size (NxN)
CELL = 25              # pixels per cell
WALL_PROB = 0.30       # probability a cell is a wall (0..1)
# ----------------------------

class MazeApp:
    def __init__(self, root):
        self.root = root
        root.title("Maze Game - BFS Solver (DAA)")
        self.N = N
        self.cell = CELL

        # Canvas
        canvas_w = self.N * self.cell
        canvas_h = self.N * self.cell
        self.canvas = tk.Canvas(root, width=canvas_w, height=canvas_h, bg='white')
        self.canvas.grid(row=0, column=0, columnspan=3, padx=10, pady=10)

        # Buttons
        self.btn_gen = tk.Button(root, text="Generate Maze", command=self.generate_and_draw)
        self.btn_gen.grid(row=1, column=0, sticky='ew', padx=5, pady=5)

        self.btn_solve = tk.Button(root, text="Solve Maze", command=self.solve_and_draw)
        self.btn_solve.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        self.btn_clear = tk.Button(root, text="Clear Path", command=self.clear_path)
        self.btn_clear.grid(row=1, column=2, sticky='ew', padx=5, pady=5)

        # Status label
        self.status = tk.Label(root, text="Click Generate Maze", anchor='w')
        self.status.grid(row=2, column=0, columnspan=3, sticky='ew', padx=10)

        # initial maze
        self.maze = None
        self.path = None
        self.generate_and_draw()

    def generate_maze(self):
        """Generate random maze: 1=open, 0=wall. Guarantee start and goal open."""
        maze = [[1 if random.random() > WALL_PROB else 0 for _ in range(self.N)] for _ in range(self.N)]
        maze[0][0] = 1
        maze[self.N - 1][self.N - 1] = 1
        return maze

    def draw_maze(self):
        self.canvas.delete("all")
        for i in range(self.N):
            for j in range(self.N):
                x0 = j * self.cell
                y0 = i * self.cell
                x1 = x0 + self.cell
                y1 = y0 + self.cell
                if self.maze[i][j] == 0:
                    self.canvas.create_rectangle(x0, y0, x1, y1, fill="black", outline="gray")
                else:
                    self.canvas.create_rectangle(x0, y0, x1, y1, fill="white", outline="lightgray")

        # draw start and goal
        self._fill_cell(0, 0, "green")                   # Start
        self._fill_cell(self.N - 1, self.N - 1, "red")   # Goal

    def _fill_cell(self, r, c, color, alpha=1.0):
        x0 = c * self.cell + 2
        y0 = r * self.cell + 2
        x1 = x0 + self.cell - 4
        y1 = y0 + self.cell - 4
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline='')

    def generate_and_draw(self):
        self.maze = self.generate_maze()
        self.path = None
        self.draw_maze()
        self.status.config(text=f"Generated {self.N}x{self.N} maze. Click Solve Maze.")

    def clear_path(self):
        self.path = None
        if self.maze is not None:
            self.draw_maze()
            self.status.config(text="Path cleared.")

    def solve_and_draw(self):
        if self.maze is None:
            self.status.config(text="No maze to solve. Generate one first.")
            return

        path = self.bfs_shortest_path((0, 0), (self.N - 1, self.N - 1))
        if path is None:
            self.status.config(text="No path found between Start and Goal.")
            # still show maze
            self.draw_maze()
            return

        self.path = path
        # redraw maze then overlay path
        self.draw_maze()
        # Draw path (skip start and goal colors are already drawn)
        for (r, c) in path:
            if (r, c) not in ((0, 0), (self.N - 1, self.N - 1)):
                self._fill_cell(r, c, "yellow")

        self.status.config(text=f"Path found with length {len(path)} (BFS shortest).")

    def bfs_shortest_path(self, start, goal):
        """Return list of (r,c) from start to goal inclusive or None if no path.
           Maze is self.maze with 1=open, 0=wall.
        """
        N = self.N
        maze = self.maze
        sr, sc = start
        gr, gc = goal

        if maze[sr][sc] == 0 or maze[gr][gc] == 0:
            return None

        q = deque()
        q.append((sr, sc))
        visited = [[False]*N for _ in range(N)]
        visited[sr][sc] = True
        parent = dict()  # child -> parent mapping for reconstruction

        # 4-neighbors: up, down, left, right
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        while q:
            r, c = q.popleft()
            if (r, c) == (gr, gc):
                # reconstruct path
                path = []
                cur = (gr, gc)
                while cur != (sr, sc):
                    path.append(cur)
                    cur = parent[cur]
                path.append((sr, sc))
                path.reverse()
                return path

            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < N and 0 <= nc < N:
                    if not visited[nr][nc] and maze[nr][nc] == 1:
                        visited[nr][nc] = True
                        parent[(nr, nc)] = (r, c)
                        q.append((nr, nc))

        return None  # no path

if __name__ == "__main__":
    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()
