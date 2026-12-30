import random
from collections import deque

import heapq
 
import numpy as np
 
directions = [(0,1),(1,0),(0,-1),(-1,0)]
 
 
def create_maze(dim):
    maze = np.ones((dim*2+1,dim*2+1))
 
    x,y = (0,0)
    maze[2*x+1,2*y+1] = 0
 
    stack = [(x,y)]
    while len(stack) > 0:
        x, y = stack[-1]
 
        random.shuffle(directions)
 
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if (nx >= 0 and ny >= 0 and nx < dim and ny < dim) and maze[2*nx+1, 2*ny+1] ==1:
                maze[2*nx+1, 2*ny+1] = 0
                maze[2*x+1+dx, 2*y+1+dy] = 0
                stack.append((nx, ny))
                break
        else:
            stack.pop()
 
    maze[1,0] = 0
    maze[-2,-2] = 0
 
    return maze
 
 
def add_connections(maze, probability=0.08):
    rows, cols = maze.shape
 
    for y in range(1, rows-1, 2):
        for x in range(1, cols-1, 2):
            if x + 2 < cols:
                if random.random() < probability:
                    maze[y][x+1] = 0
            if y + 2 < rows:
                if random.random() < probability:
                    maze[y+1][x] = 0
 
    return maze


#Helper Functions

def heuristic(position, end):
    x, y = position
    end_x, end_y = end

    return abs(end_x - x) + abs(end_y - y)



 
 
def bfs(maze, start, end):
    rows, cols = maze.shape
    visited = {start}
    queue = deque([start])
    parents = {}
 
    while queue:
        curx, cury = queue.popleft()
        found = []
 
        for dx, dy in directions:
            x = curx + dx
            y = cury + dy
 
            if 0 <= x < cols and 0 <= y < rows:
                if maze[y][x] == 0 and (x,y) not in visited:
                    queue.append((x,y))
                    visited.add((x,y))
                    parents[(x,y)] = (curx,cury)
                    found.append((x,y))
 
        if end in visited:
            path = [end]
            while path[-1] != start:
                path.append(parents[path[-1]])
            path.reverse()
            yield found, path
            return
 
        yield found, []


def aStar(maze, start, end):
    rows, cols = maze.shape
    open_set = []
    parents = {}
 
    g_score = {start: 0}
    closed = set()
 
    heapq.heappush(
        open_set,
        (heuristic(start, end), 0, start)
    )
 
    while open_set:
        f, current_g, current = heapq.heappop(open_set)
 
        if current in closed:
            continue
 
        closed.add(current)
 
        if current == end:
            path = [end]
            while path[-1] != start:
                path.append(parents[path[-1]])
            path.reverse()
            yield [], path
            return
 
        curx, cury = current
        found = []
 
        for dx, dy in directions:
            x = curx + dx
            y = cury + dy
 
            if not (0 <= x < cols and 0 <= y < rows):
                continue
 
            if maze[y][x] != 0:
                continue
 
            neighbor = (x,y)
 
            if neighbor in closed:
                continue
 
            tentative_g = current_g + 1
 
            if tentative_g < g_score.get(neighbor, float("inf")):
                parents[neighbor] = current
                g_score[neighbor] = tentative_g
                found.append(neighbor)
 
                f = tentative_g + heuristic(neighbor, end)
 
                heapq.heappush(
                    open_set,
                    (f, tentative_g, neighbor)
                )
 
        yield found, []

    

 
 
ALGORITHMS = {
    "BFS": bfs,
    "ASTAR": aStar
}
 