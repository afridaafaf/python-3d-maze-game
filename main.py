# main.py
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

import time
import sys

from state import make_initial_state
from level import load_level
from render import draw_scene
from logic import update
import input_handlers

# global state
STATE = make_initial_state()
_last_time = None

def display():
    draw_scene(STATE)
    glutSwapBuffers()

def idle():
    global _last_time
    now = time.time()
    if _last_time is None:
        _last_time = now
    dt = now - _last_time
    _last_time = now

    update(STATE, dt)
    glutPostRedisplay()

def init_gl():
    glEnable(GL_DEPTH_TEST) # Permitted for visualization
    
    # Setup projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, 1.0, 1.0, 2000.0)
    glMatrixMode(GL_MODELVIEW)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(900, 700)
    glutInitWindowPosition(50, 50)
    glutCreateWindow(b"3D MAZE GAME")

    init_gl()

    # Set state reference in input_handlers for callbacks
    input_handlers.STATE = STATE

    # Load initial level
    load_level(1, STATE)

    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(input_handlers.keyboardListener)
    glutSpecialFunc(input_handlers.specialKeyListener)
    glutMouseFunc(input_handlers.mouseListener)

    glutMainLoop()

if __name__ == "__main__":
    main()
