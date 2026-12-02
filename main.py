"""
This is a very crude 3D graphics example for python's library pygame.
Feel free to use whatever you want.

This system lacks proper quaternions, sophisticated input handling, depth sorting, clipping, etc.
But, it works!
"""

import logging
import math
import time

import numpy
import pygame

from graphics_functions import (
    clamp,
    clip_points,
    project_points,
    rotate_camera,
    rotate_points,
    scale_points,
)

pygame.init()

#system setup
screen_size = (750, 500)
target_fps = 60

screen = pygame.display.set_mode(screen_size)
pygame.display.set_caption("super cool graphics testing")
clock = pygame.time.Clock()

running = True

system_font = pygame.font.SysFont("Times New Roman", 12)

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename="main_logfie.log",
    level=logging.INFO,
    format="%(asctime)s:%(levelname)s:%(message)s",
    filemode="w"
)

#rendering variables
frame = 0
start_time = time.time()
depth_buffer = []
draw_order = []
mouse_locked = False
render_objects = []

class GameObject:
    def __init__(self, type, position, rotation, scale, color, texture=None):
        self.type = type
        self.position = position
        self.rotation = rotation
        self.scale = scale
        self.color = color
        self.points = None

        if self.type == 'triangle':
            self.points = triangle_points
            self.type = 'render_triangle'
            render_objects.append(self)
        if self.type == 'plane':
            render_objects.append(
                GameObject('render_triangle', position, rotation, scale, color)
            )
            render_objects.append(    
                GameObject('render_plane_half', position, rotation, scale, color)
            )

        if self.type == 'render_triangle':
            self.points = triangle_points

        if self.type == 'render_plane_half':
            self.points = -numpy.array(triangle_points)
        if self.type == 'render_texture':
            width, height = self.texture.get_size()
            self.points = [[width/2, height/2, 0],
                           [-width/2, height/2, 0],
                           [width/2, -height/2, 0],
                           [-width/2, -height/2, 0]
                        ]

    def get_transformed_points(self, camera):
        points = scale_points(self.points, self.scale)
        if self.type == 'render_texture':
            points = rotate_points(points, [
                -camera.rotation[0],
                -camera.rotation[1],
                -camera.rotation[2]
                ])
        else:
            points = rotate_points(points, self.rotation)
        points = numpy.add(points, numpy.subtract(
        self.position, camera.position))

        return list(-numpy.array(points))

class Camera:
    def __init__(self, position, rotation, clipping_distance, focal_length):
        self.position = position
        self.rotation = rotation
        self.clipping_distance = clipping_distance
        self.focal_length = focal_length
        self.x_input = 0
        self.y_input = 0
        self.z_input = 0
        self.move_speed = 0.25
        self.sensitivity = 0.1
        self.move_direction = [0, 0, 0]
        self.orientation_forward = [0, 0, 0]
        self.orientation_right = [0, 0, 0]
        self.orientation_up = [0, 0, 0]
        self.velocity = [0, 0, 0]
        self.linear_damping = 0.1

    def get_camera_points(self, points):
        camera_points = rotate_camera(points, self.rotation)
        camera_points = clip_points(camera_points, self.clipping_distance)

        return camera_points

    def handle_input(self, keys, mouse_pos):
        rx = self.rotation[0] * (math.pi / 180)
        ry = self.rotation[1] * (math.pi / 180)

        if mouse_locked:
            self.rotation[0] += mouse_pos[1] * self.sensitivity
            self.rotation[1] -= mouse_pos[0] * self.sensitivity
        self.rotation[0] = clamp(self.rotation[0], -89, 89)

        if keys[pygame.key.key_code('a')] == True:
            self.x_input = 1
        elif keys[pygame.key.key_code('d')] == True:
            self.x_input = -1
        else:
            self.x_input = 0

        if keys[pygame.key.key_code('r')] == True:
            self.y_input = 1
        elif keys[pygame.key.key_code('f')] == True:
            self.y_input = -1
        else:
            self.y_input = 0

        if keys[pygame.key.key_code('w')] == True: 
            self.z_input = 1
        elif keys[pygame.key.key_code('s')] == True:
            self.z_input = -1
        else:
            self.z_input = 0

        self.orientation_forward = [math.sin(ry) * math.cos(rx), -math.sin(rx), -math.cos(ry) * math.cos(rx)]
        self.orientation_right = [math.cos(ry), 0, math.sin(ry)]
        self.orientation_up = [math.sin(ry) * math.sin(rx), math.cos(rx), -math.cos(ry) * math.sin(rx)]

        raw_direction = numpy.add(
            numpy.add(
                numpy.multiply(self.orientation_forward, self.z_input * self.move_speed),
                numpy.multiply(self.orientation_right, self.x_input * self.move_speed)
            ),
            numpy.multiply(self.orientation_up, self.y_input * self.move_speed)
        )

        if numpy.linalg.norm(raw_direction) != 0:
            self.move_direction = raw_direction / numpy.linalg.norm(raw_direction)
        else:
            self.move_direction = raw_direction

triangle_points = [
    [-50,-50,0],
    [-50,50,0],
    [50,-50,0]
]

setup_objects = [
    GameObject("plane", (0,0,1000), (45,0,0), (1,1,1), (155,155,155)),
    GameObject("plane", (100,0,1000), (0,45,0), (1,1,1), (155,155,155)),
    GameObject("plane", (200,0,1000), (0,0,45), (1,1,1), (155,155,155)),

    GameObject("plane", (0,0,250), (0,0,0), (1,1,1), (155,0,0)),
    GameObject("plane", (100,0,250), (0,0,0), (1,1,1), (0,155,0)),
    GameObject("plane", (200,0,250), (0,0,0), (1,1,1), (0,0,155)),
    GameObject("plane", (0,0,500), (0,0,0), (1,1,1), (65,50,0)),
    GameObject("plane", (100,0,500), (0,0,0), (1,1,1), (50,175,80)),
    GameObject("plane", (200,0,500), (0,0,0), (1,1,1), (0,100,200)),
    GameObject("plane", (0,0,750), (0,0,0), (1,1,1), (155,155,155)),
    GameObject("plane", (100,0,750), (0,0,0), (1,1,1), (155,155,155)),
    GameObject("plane", (200,0,750), (0,0,0), (1,1,1), (155,155,155)),

    GameObject("plane", (0,0,-200), (-45,0,0), (5,5,5), (100,155,155))
]

player_camera = Camera([0,0,-200], [0,180,0], 10, 500)

def render_object(objectID):
    obj = render_objects[objectID]
    color = obj.color
    transformed_points = obj.get_transformed_points(player_camera)

    camera_points = player_camera.get_camera_points(transformed_points)

    if not camera_points:
        return

    #project onto 2D screen
    flat_points = project_points(camera_points, player_camera.focal_length, screen_size)

    if not flat_points:
        return
        
    x_values = []
    y_values = []
    for point in flat_points:
        x_values.append(point[0])
        y_values.append(point[1])
            
    if not len(x_values) > 0:
        return

    z_values = []

    for point in camera_points:
        z_values.append(point[2])
    
    #populate debth buffer with current object's id and max z value
    depth_buffer[objectID] = ([objectID, sum(z_values)/len(z_values)])

    if not max(x_values) <= 0 and not min(x_values) >= screen_size[0]:
        pygame.draw.polygon(
            screen,
            color,
            tuple(flat_points),
            width=0
        )

def render_loop():
    global frame
    global draw_order

    #clear screen
    screen.fill((30, 30, 30)) 

    if frame == 0:
        initialize()

    frame += 1
    
    draw_order = list(depth_buffer)
    
    draw_order.sort(key = lambda obj: obj[1], reverse=True)

    for obj in draw_order:
        render_object(obj[0])

    #debug information
    screen.blit(system_font.render(f"FPS: {int(frame / (time.time() - start_time))}", True, (255, 255, 255)), (20, 20))
    screen.blit(system_font.render(f"Frame: {frame}", True, (255, 255, 255)), (20, 40))
    screen.blit(system_font.render(f"Objects: {len(depth_buffer)}", True, (255, 255, 255)), (20, 60))
    screen.blit(system_font.render(f"Position: {
        int(player_camera.position[0]),
        int(player_camera.position[1]),
        int(player_camera.position[2])
        }",
        True, (255, 255, 255)), (20, 80))
    
def initialize():
    for i in range(len(render_objects)):
        depth_buffer.append([i, 100])
        render_object(i)

def apply_movement():
    #add input to velcity, cap with increasing velocity
    player_camera.velocity = numpy.add(
        player_camera.velocity,
        numpy.subtract(player_camera.move_direction,
                       numpy.multiply(player_camera.velocity,
                                      player_camera.linear_damping
                                     )
                       )
    )

    player_camera.position = numpy.add(player_camera.position, player_camera.velocity)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    render_loop()

    player_camera.handle_input(pygame.key.get_pressed(), pygame.mouse.get_rel())

    if pygame.key.get_pressed()[pygame.key.key_code('escape')] == True:
        mouse_locked = False
    if pygame.mouse.get_pressed(num_buttons=3)[0] == True:
        mouse_locked = True

    if mouse_locked:
        pygame.mouse.set_pos(screen_size[0]/2, screen_size[1]/2)
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)
        pygame.mouse.set_relative_mode(True)
    else:
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)
        pygame.mouse.set_relative_mode(False)
    
    apply_movement()

    pygame.display.flip()
    clock.tick(target_fps)