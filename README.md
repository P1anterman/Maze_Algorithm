# Maze Pathfinding Visualizer

A Python-based maze generation and pathfinding visualization application built with Pygame.

This project generates random mazes and visualizes how different pathfinding algorithms explore them to find a route from a starting point to a destination.

## Features

- Random maze generation.
- **Breadth-First Search (BFS)** pathfinding.
- **A* Search** pathfinding.
- Real-time visualization of explored cells and the final path.
- Adjustable maze dimensions.
- Adjustable simulation speed.
- Step-by-step algorithm execution.
- Side-by-side algorithm performance comparison.

## Algorithms

### Breadth-First Search (BFS)

Explores neighboring cells level by level until it reaches the destination. Finds the shortest path in an unweighted maze.

### A* Search

Uses a heuristic to estimate the remaining distance to the destination, helping guide the search toward the goal while finding an optimal path when using an appropriate heuristic.

## Performance Comparison

The application tracks and displays:

- Number of cells explored.
- Final path length.
- Percentage of the maze explored.

This allows users to compare how BFS and A* approach the same maze.

## Controls

| Action | Key |
|---|---|
| Run / Pause | Space |
| Step once | S |
| Generate new maze | N |
| Reset search | R |
| Change algorithm | A |
| Change maze size | M |

## Technologies Used

- Python
- Pygame
- NumPy
- Heap-based priority queue for A*

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/P1anterman/Maze_Algorithm
   ```

2. Navigate to the project directory:

   ```bash
   cd Application
   ```

3. Install the dependencies:

   ```bash
   pip install pygame numpy
   ```

4. Run the application:

   ```bash
   python Gui.py
   ```

## Future Improvements

- Additional pathfinding algorithms.
- More advanced maze generation methods.
- Additional visualization and performance metrics.
