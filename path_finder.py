import pygame
import heapq
import sys
import math
import time
import random

pygame.init()

# ============= FULLSCREEN SETUP =============
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
ROWS = 40
CELL = WIDTH // ROWS
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("🧭 The Path Finder — Dijkstra's Algorithm (Cyber Animated)")

# ============= COLORS (CYBER BLUE-GREEN THEME) =============
CYBER_BG1 = (5, 10, 25)
CYBER_BG2 = (0, 25, 50)
GRID = (30, 50, 70)
WALL = (15, 160, 140)
START = (0, 255, 140)
END = (255, 80, 100)
OPEN = (0, 200, 255)
CLOSED = (0, 100, 200)
PATH = (255, 255, 150)
TEXT = (160, 255, 255)

font = pygame.font.SysFont("consolas", 24, bold=True)

# ============= NODE CLASS =============
class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = row * CELL
        self.y = col * CELL
        self.color = CYBER_BG1
        self.neighbors = []
        self.distance = float("inf")
        self.visited = False
        self.previous = None
        self.pulse = random.uniform(0, math.pi * 2)  # For glow animation phase

    def get_pos(self):
        return self.row, self.col

    def is_wall(self):
        return self.color == WALL

    def reset(self):
        self.color = CYBER_BG1
        self.visited = False
        self.distance = float("inf")
        self.previous = None

    def make_wall(self):
        self.color = WALL

    def make_start(self):
        self.color = START

    def make_end(self):
        self.color = END

    def make_open(self):
        self.color = OPEN

    def make_closed(self):
        self.color = CLOSED

    def make_path(self):
        self.color = PATH

    def draw(self, time_step):
        rect = pygame.Rect(self.x, self.y, CELL - 1, CELL - 1)
        color = self.color

        # Cyber pulse animation
        if self.color in (OPEN, CLOSED, PATH, START, END):
            intensity = abs(math.sin(time_step + self.pulse))
            glow = tuple(min(255, int(c + intensity * 80)) for c in color)
            pygame.draw.rect(screen, glow, rect)
            pygame.draw.rect(screen, (0, 255, 255), rect, 1)
        else:
            pygame.draw.rect(screen, color, rect)

    def update_neighbors(self, grid):
        self.neighbors = []
        directions = [(1,0), (-1,0), (0,1), (0,-1)]
        for dx, dy in directions:
            new_row = self.row + dx
            new_col = self.col + dy
            if 0 <= new_row < ROWS and 0 <= new_col < ROWS:
                neighbor = grid[new_row][new_col]
                if not neighbor.is_wall():
                    self.neighbors.append(neighbor)

# ============= GRID FUNCTIONS =============
def make_grid():
    grid = []
    for i in range(ROWS):
        grid.append([])
        for j in range(ROWS):
            grid[i].append(Node(i, j))
    return grid

def draw_grid():
    for i in range(ROWS):
        pygame.draw.line(screen, GRID, (0, i * CELL), (WIDTH, i * CELL), 1)
        pygame.draw.line(screen, GRID, (i * CELL, 0), (i * CELL, HEIGHT), 1)

def draw(grid, time_step):
    # Animated gradient background
    r = 5 + int(30 * abs(math.sin(time_step * 0.3)))
    g = 15 + int(40 * abs(math.sin(time_step * 0.4)))
    b = 25 + int(60 * abs(math.sin(time_step * 0.5)))
    screen.fill((r, g, b))

    for row in grid:
        for node in row:
            node.draw(time_step)
    draw_grid()
    pygame.display.update()

# ============= DIJKSTRA ALGORITHM =============
def dijkstra(draw, grid, start, end):
    count = 0
    pq = []
    start.distance = 0
    heapq.heappush(pq, (0, count, start))

    while pq:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        current = heapq.heappop(pq)[2]

        if current.visited:
            continue
        current.visited = True

        if current == end:
            temp = current
            while temp.previous:
                temp.make_path()
                temp = temp.previous
                draw()
            end.make_end()
            start.make_start()
            return True

        for neighbor in current.neighbors:
            temp_distance = current.distance + 1
            if temp_distance < neighbor.distance:
                neighbor.distance = temp_distance
                neighbor.previous = current
                heapq.heappush(pq, (neighbor.distance, count, neighbor))
                neighbor.make_open()

        draw()
        if current != start:
            current.make_closed()

    return False

# ============= MAIN LOOP =============
def main():
    grid = make_grid()
    start = None
    end = None
    running = True
    clock = pygame.time.Clock()
    time_step = 0

    while running:
        time_step += 0.05
        draw(grid, time_step)

        # Cyber HUD text
        text = font.render("CYBER PATH FINDER  —  SPACE: Run | R: Reset | ESC: Exit", True, TEXT)
        screen.blit(text, (WIDTH//2 - 350, HEIGHT - 40))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

            if pygame.mouse.get_pressed()[0]:  # Left click
                pos = pygame.mouse.get_pos()
                row = pos[0] // CELL
                col = pos[1] // CELL
                if row < ROWS and col < ROWS:
                    node = grid[row][col]
                    if not start and node != end:
                        start = node
                        start.make_start()
                    elif not end and node != start:
                        end = node
                        end.make_end()
                    elif node != end and node != start:
                        node.make_wall()

            elif pygame.mouse.get_pressed()[2]:  # Right click
                pos = pygame.mouse.get_pos()
                row = pos[0] // CELL
                col = pos[1] // CELL
                if row < ROWS and col < ROWS:
                    node = grid[row][col]
                    node.reset()
                    if node == start:
                        start = None
                    elif node == end:
                        end = None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and start and end:
                    for row in grid:
                        for node in row:
                            node.update_neighbors(grid)
                    dijkstra(lambda: draw(grid, time_step), grid, start, end)

                if event.key == pygame.K_r:
                    grid = make_grid()
                    start = None
                    end = None

        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()
