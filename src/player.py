from math import sin, cos, radians
from panda3d.core import Vec3
from config import *


class Player:
    def __init__(self, parent):
        self.node = parent.attachNewNode("player")
        self.node.setPos(0, 0, PLAYER_HEIGHT)
        self.yaw = self.node.attachNewNode("yaw")
        self.pitch = self.yaw.attachNewNode("pitch")
        base.cam.reparentTo(self.pitch)
        base.cam.setPos(0, 0, 0)
        base.cam.setHpr(0, 0, 0)
        self.heading = 0.0
        self.pitch_angle = 0.0
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.base_speed = PLAYER_BASE_SPEED
        self.speed = self.base_speed
        self.alive = True
        self.keys = {}

    def reset(self):
        self.node.setPos(0, 0, PLAYER_HEIGHT)
        self.heading = 0.0
        self.pitch_angle = 0.0
        self.yaw.setH(0)
        self.pitch.setP(0)
        self.hp = self.max_hp
        self.speed = self.base_speed
        self.alive = True
        self.keys = {}

    def look(self, dx, dy):
        self.heading -= dx * MOUSE_SENSITIVITY
        self.pitch_angle = max(-89.0, min(89.0, self.pitch_angle - dy * MOUSE_SENSITIVITY))
        self.yaw.setH(self.heading)
        self.pitch.setP(self.pitch_angle)

    def camera_pos(self):
        return Vec3(self.node.getX(), self.node.getY(), self.node.getZ())

    def view_forward(self):
        theta = radians(self.heading)
        phi = radians(self.pitch_angle)
        return Vec3(
            -sin(theta) * cos(phi),
            cos(theta) * cos(phi),
            sin(phi),
        )

    def update(self, dt):
        theta = radians(self.heading)
        fx, fy = -sin(theta), cos(theta)
        rx, ry = cos(theta), sin(theta)
        mx = my = 0.0
        if self.keys.get("w"):
            mx += fx
            my += fy
        if self.keys.get("s"):
            mx -= fx
            my -= fy
        if self.keys.get("d"):
            mx += rx
            my += ry
        if self.keys.get("a"):
            mx -= rx
            my -= ry
        length = (mx * mx + my * my) ** 0.5
        if length > 0.001:
            speed = self.speed * (PLAYER_SPRINT_MULT if self.keys.get("shift") else 1.0)
            nx = self.node.getX() + mx / length * speed * dt
            ny = self.node.getY() + my / length * speed * dt
            dist = (nx * nx + ny * ny) ** 0.5
            if dist > ARENA_RADIUS - 1.0:
                scale = (ARENA_RADIUS - 1.0) / dist
                nx *= scale
                ny *= scale
            self.node.setX(nx)
            self.node.setY(ny)

    def take_damage(self, amount):
        if not self.alive:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
