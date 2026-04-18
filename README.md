# 3D Maze Game (Python + OpenGL)

## Overview
This project is a 3D maze exploration game built using Python and OpenGL.  
Players navigate through a maze while avoiding enemies, collecting keys and coins, unlocking doors, and reaching the exit.

The game includes multiple gameplay mechanics such as enemy AI, camera systems, day–night cycles, and interactive objects.

## Game Features

### 3D Maze Environment
- Maze built using cube-based walls
- Three difficulty levels
- Coins, keys, treasures, and exit objects

### Camera System
Three camera modes:

1 → Top-down view  
2 → Third-person view  
3 → First-person view

### Player Controls
W → Move forward  
S → Move backward  
A / D → Rotate or move sideways  

### Enemy AI
Enemies patrol the maze and chase the player when detected.

### Day–Night Cycle
The environment transitions between day and night.  
During night mode visibility is reduced.

### Flashlight Modes
F → Wide beam flashlight  
G → Focused beam flashlight

### Key–Door System
Keys unlock matching colored doors:

- Pink key → Pink door
- Blue key → Blue door
- Yellow key → Yellow door

### Survival System
- Player starts with **3 lives**
- Safe zones protect the player from enemy attacks
- Time limits exist for each level

## Technologies Used

- Python
- PyOpenGL
- GLUT
- OpenGL rendering
- Game state management

## Project Structure

- `main.py` → game entry point
- `render.py` → rendering system
- `logic.py` → gameplay logic
- `input_handlers.py` → keyboard & mouse controls
- `camera.py` → camera system
- `level.py` → maze levels
- `entities.py` → game object definitions
- `state.py` → game state management
- `config.py` → game configuration

## Author
Afrida Afaf  
BRAC University – Computer Science and Engineering
