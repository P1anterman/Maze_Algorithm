import sys
import traceback

import pygame

from Application.Algorithms import ALGORITHMS, create_maze, add_connections

TOKENS = {
    "color": {
        "paper": "#101114",
        "raised": "#1c1e23",
        "wall": "#383b43",
        "ink": "#ececee",
        "muted": "#9a9da6",
        "hairline": "#33363d",
        "accent": "#ff4d5e",
        "visited": "#6e3440",
        "path": "#ffd166",
        "start": "#3ecf8e",
        "end": "#5b8cff",
    },
    "space": {"unit": 8, "margin": 16, "row": 32, "metric": 28},
    "type": {"family": "helveticaneue,helvetica,arial,liberationsans", "small": 13, "body": 15, "title": 22},
    "line": {"hair": 1},
}
SPACE, LINE = TOKENS["space"], TOKENS["line"]

DROPDOWNS = ("algorithm", "size", "speed")
MAZE_SIZES = [10, 20, 40, 80]
SPEEDS = [5, 15, 40, 100, 250, 600]
CONNECTION_CHANCE = 0.25
FPS = 60


def column(start, span):
    return SPACE["margin"] + start * 78, span * 78 - SPACE["unit"]


WINDOW = (960, 720)
MAZE = pygame.Rect(column(0, 8)[0], 56, 616, 616)
SIDE_X, SIDE_W = column(8, 4)
CONTROLS = ["run", "step", "new", "reset", "algorithm", "size", "speed"]
ROWS = {name: pygame.Rect(SIDE_X, 56 + i * SPACE["row"], SIDE_W, SPACE["row"]) for i, name in enumerate(CONTROLS)}
METRICS_Y = 304
GRAPH = pygame.Rect(SIDE_X, 480, SIDE_W, 192)


def color(name):
    return pygame.Color(TOKENS["color"][name])


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Maze pathfinding")
        pygame.key.set_repeat(300, 60)
        self.screen = pygame.display.set_mode(WINDOW)
        family = TOKENS["type"]["family"]
        self.fonts = {name: pygame.font.SysFont(family, TOKENS["type"][name]) for name in ("small", "body", "title")}
        self.algorithm_index, self.size_index, self.speed_index = 0, 1, 2
        self.menu = None
        self.generate()

    def generate(self):
        size = MAZE_SIZES[self.size_index]
        self.maze = add_connections(create_maze(size), CONNECTION_CHANCE)
        self.start = (0, 1)
        self.end = (self.maze.shape[1] - 2, self.maze.shape[0] - 2)
        self.open_cells = int((self.maze == 0).sum())
        self.results = {}
        self.reset()

    def reset(self):
        self.visited, self.path = set(), []
        self.steps, self.pending = 0, 0
        self.state, self.error = "ready", ""
        self.search = None
        if not ALGORITHMS:
            return self.fail("ALGORITHMS is empty. Add a function to it in algorithms.py.")
        self.name = list(ALGORITHMS)[self.algorithm_index]
        try:
            self.search = ALGORITHMS[self.name](self.maze, self.start, self.end)
        except Exception as problem:
            self.fail(problem)

    def fail(self, problem):
        if isinstance(problem, Exception):
            traceback.print_exc()
            problem = f"{type(problem).__name__}: {problem}. Details are in the terminal."
        self.state, self.error = "error", str(problem)

    def step(self):
        if self.state in ("found", "no path", "error"):
            return
        try:
            cells, path = next(self.search)
            self.visited.update(cells)
            self.path = list(path)
        except StopIteration:
            self.state = "no path"
            return
        except Exception as problem:
            return self.fail(problem)
        self.steps += 1
        if self.path:
            self.state = "found"
            self.results[self.name] = (len(self.visited), len(self.path) - 1)

    def toggle(self):
        if self.state == "error":
            return
        if self.state in ("found", "no path"):
            self.reset()
        self.state = "paused" if self.state == "running" else "running"

    def activate(self, name, direction=1):
        if name == "run":
            self.toggle()
        elif name == "step":
            if self.state == "running":
                self.state = "paused"
            self.step()
        elif name == "new":
            self.generate()
        elif name == "reset":
            self.reset()
        elif name == "algorithm" and ALGORITHMS:
            self.algorithm_index = (self.algorithm_index + direction) % len(ALGORITHMS)
            self.reset()
        elif name == "size":
            self.size_index = (self.size_index + direction) % len(MAZE_SIZES)
            self.generate()
        elif name == "speed":
            self.speed_index = max(0, min(len(SPEEDS) - 1, self.speed_index + direction))

    def options(self, name):
        if name == "algorithm":
            return list(ALGORITHMS), self.algorithm_index
        if name == "size":
            return [f"{n} × {n}" for n in MAZE_SIZES], self.size_index
        return [str(n) for n in SPEEDS], self.speed_index

    def option_rect(self, name, index):
        return ROWS[name].move(0, (index + 1) * SPACE["row"])

    def choose(self, name, index):
        if name == "algorithm":
            self.algorithm_index = index
            self.reset()
        elif name == "size":
            self.size_index = index
            self.generate()
        else:
            self.speed_index = index

    def click(self, position):
        opened, self.menu = self.menu, None
        if opened:
            for index in range(len(self.options(opened)[0])):
                if self.option_rect(opened, index).collidepoint(position):
                    return self.choose(opened, index)
        for name in CONTROLS:
            if ROWS[name].collidepoint(position):
                if name not in DROPDOWNS:
                    self.activate(name)
                elif name != opened:
                    self.menu = name

    def draw_menu(self):
        if not self.menu:
            return
        labels, chosen = self.options(self.menu)
        for index, label in enumerate(labels):
            rect = self.option_rect(self.menu, index)
            hovered = rect.collidepoint(pygame.mouse.get_pos())
            self.screen.fill(color("hairline" if hovered else "raised"), rect)
            self.hairline(rect.bottom - 1)
            self.text(label, rect.x + 16, rect.y + 8, tone="accent" if index == chosen else "ink")

    def key(self, event):
        shift = -1 if event.mod & pygame.KMOD_SHIFT else 1
        self.menu = None
        shortcuts = {pygame.K_SPACE: "run", pygame.K_s: "step", pygame.K_n: "new",
                     pygame.K_r: "reset", pygame.K_a: "algorithm", pygame.K_m: "size"}
        if event.key in shortcuts:
            self.activate(shortcuts[event.key], shift)
        elif event.key in (pygame.K_MINUS, pygame.K_EQUALS):
            self.activate("speed", 1 if event.key == pygame.K_EQUALS else -1)

    def text(self, words, x, y, size="body", tone="ink", right=False):
        image = self.fonts[size].render(words, True, color(tone))
        self.screen.blit(image, (x - image.get_width() if right else x, y))

    def number(self, value, right, y, size="body"):
        font = self.fonts[size]
        width = max(font.size(digit)[0] for digit in "0123456789")
        for character in reversed(value):
            advance = width if character.isdigit() else font.size(character)[0]
            right -= advance
            image = font.render(character, True, color("ink"))
            self.screen.blit(image, (right + (advance - image.get_width()) // 2, y))

    def hairline(self, y, x=SIDE_X, width=SIDE_W, tone="hairline"):
        pygame.draw.line(self.screen, color(tone), (x, y), (x + width - 1, y), LINE["hair"])

    def draw_controls(self):
        labels = {
            "run": ("Pause" if self.state == "running" else "Run", "", "Space"),
            "step": ("Step once", "", "S"),
            "new": ("New maze", "", "N"),
            "reset": ("Reset search", "", "R"),
            "algorithm": ("Algorithm", self.name if ALGORITHMS else "None", "A"),
            "size": ("Size", f"{MAZE_SIZES[self.size_index]} × {MAZE_SIZES[self.size_index]}", "M"),
            "speed": ("Steps per second", str(SPEEDS[self.speed_index]), "- ="),
        }
        for name in CONTROLS:
            rect = ROWS[name]
            label, value, key = labels[name]
            self.hairline(rect.y)
            self.text(label, rect.x + 8, rect.y + 8)
            self.number(value, rect.right - 64, rect.y + 8)
            if name in DROPDOWNS:
                x, y = rect.right - 52, rect.centery - 2
                pygame.draw.polygon(self.screen, color("muted"), [(x, y), (x + 8, y), (x + 4, y + 5)])
            self.text(key, rect.right - 8, rect.y + 9, "small", "muted", right=True)

    def draw_metrics(self):
        length = str(len(self.path) - 1) if self.path else "—"
        coverage = f"{100 * len(self.visited) / self.open_cells:.1f}%"
        rows = [("Steps", str(self.steps)), ("Cells explored", str(len(self.visited))),
                ("Open cells", str(self.open_cells)), ("Explored share", coverage), ("Path length", length)]
        for index, (label, value) in enumerate(rows):
            y = METRICS_Y + index * SPACE["metric"]
            self.hairline(y, tone="ink" if index == 0 else "hairline")
            self.text(label, SIDE_X + 8, y + 6, tone="muted")
            self.number(value, SIDE_X + SIDE_W - 8, y + 6)

    def draw_graph(self):
        self.hairline(GRAPH.y, tone="ink")
        self.text("Cells explored on this maze", GRAPH.x + 8, GRAPH.y + 8, "small", "muted")
        self.text("Path", GRAPH.right - 8, GRAPH.y + 8, "small", "muted", right=True)
        if not self.results:
            self.text("Finish a run to compare.", GRAPH.x + 8, GRAPH.y + 40, tone="muted")
            return
        most = max(explored for explored, _ in self.results.values()) or 1
        shown = list(self.results.items())[-5:]
        for index, (name, (explored, length)) in enumerate(shown):
            y = GRAPH.y + 32 + index * SPACE["row"]
            self.text(name, GRAPH.x + 8, y + 4)
            width = max(2, 120 * explored // most)
            self.screen.fill(color("accent"), (GRAPH.x + 72, y + 6, width, 14))
            self.number(str(explored), GRAPH.x + 244, y + 4)
            self.number(str(length), GRAPH.right - 8, y + 4)

    def draw_maze(self):
        rows, cols = self.maze.shape
        path = set(self.path)
        for y in range(rows):
            for x in range(cols):
                left, top = MAZE.x + x * MAZE.width // cols, MAZE.y + y * MAZE.height // rows
                right, bottom = MAZE.x + (x + 1) * MAZE.width // cols, MAZE.y + (y + 1) * MAZE.height // rows
                tone = "wall" if self.maze[y][x] == 1 else None
                if (x, y) in self.visited:
                    tone = "visited"
                if (x, y) in path:
                    tone = "path"
                if (x, y) == self.start:
                    tone = "start"
                if (x, y) == self.end:
                    tone = "end"
                if tone:
                    self.screen.fill(color(tone), (left, top, right - left, bottom - top))
        pygame.draw.rect(self.screen, color("hairline"), MAZE.inflate(2, 2), LINE["hair"])

    def draw_status(self):
        messages = {
            "ready": "Ready. Press Space to run.",
            "running": "Running.",
            "paused": "Paused. S steps once, Space resumes.",
            "found": "Path found. Space runs again, N makes a new maze.",
            "no path": "No path found. Press N for a new maze, or check your search.",
            "error": self.error,
        }
        message = messages[self.state]
        while self.fonts["body"].size(message)[0] > WINDOW[0] - 2 * SPACE["margin"]:
            message = message[:-2] + "…"
        tone = "accent" if self.state in ("error", "no path") else "ink"
        self.hairline(680, SPACE["margin"], WINDOW[0] - 2 * SPACE["margin"], "ink")
        self.text(message, SPACE["margin"], 690, tone=tone)

    def draw(self):
        self.screen.fill(color("paper"))
        self.text("Maze pathfinding", SPACE["margin"], 16, "title")
        self.draw_maze()
        self.draw_controls()
        self.draw_metrics()
        self.draw_graph()
        self.draw_status()
        self.draw_menu()
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while True:
            seconds = min(clock.tick(FPS) / 1000, 0.1)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    self.key(event)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.click(event.pos)
            if self.state == "running":
                self.pending += SPEEDS[self.speed_index] * seconds
                while self.pending >= 1 and self.state == "running":
                    self.step()
                    self.pending -= 1
            self.draw()


if __name__ == "__main__":
    App().run()