import random
from math import sin, atan2, degrees
from panda3d.core import Vec3
from config import *
from meshes import make_box, make_sphere


class Enemy:
    def __init__(self, parent, kind, x, y, hp, speed, damage, scale, color, radius):
        self.kind = kind
        self.alive = True
        self.counted = False
        self.hp = hp
        self.max_hp = hp
        self.speed = speed
        self.damage = damage
        self.hit_radius = radius
        self.attack_range = ENEMY_ATTACK_RANGE * (1.6 if kind == "boss" else 1.0)
        self.attack_interval = ENEMY_ATTACK_INTERVAL * (0.7 if kind == "boss" else 1.0)
        self.attack_cooldown = 0.0
        self.dead_time = 0.0
        self.flash = 0.0
        self.tint = color
        self.aim_offset = Vec3(0, 0, 1.0 * scale)
        self.phase = random.uniform(0.0, 6.28)
        self.bob_time = 0.0
        self.node = parent.attachNewNode(kind + "_enemy")
        self.node.setPos(x, y, 0)
        self.rig = self.node.attachNewNode("rig")
        s = scale
        body = make_box(self.rig, "body", 0.7 * s, 0.7 * s, 1.1 * s)
        body.setPos(0, 0, 0.75 * s)
        head = make_sphere(self.rig, "head", 0.32 * s, 6, 8)
        head.setPos(0, 0, 1.5 * s)
        arm_l = make_box(self.rig, "arm_l", 0.18 * s, 0.18 * s, 0.9 * s)
        arm_l.setPos(-0.48 * s, 0, 1.05 * s)
        arm_l.setHpr(0, 25, 0)
        arm_r = make_box(self.rig, "arm_r", 0.18 * s, 0.18 * s, 0.9 * s)
        arm_r.setPos(0.48 * s, 0, 1.05 * s)
        arm_r.setHpr(0, -25, 0)
        self.parts = [body, head, arm_l, arm_r]
        self._apply_tint(1.0)

    def _apply_tint(self, factor):
        r = min(1.6, self.tint[0] * factor)
        g = min(1.6, self.tint[1] * factor)
        b = min(1.6, self.tint[2] * factor)
        for part in self.parts:
            part.setColorScale(r, g, b, 1.0)

    def update(self, dt, player):
        if not self.alive:
            self.dead_time += dt
            shrink = max(0.01, 1.0 - self.dead_time * 2.5)
            self.node.setScale(shrink)
            if self.dead_time > 0.55:
                self.node.hide()
            return
        tx = player.node.getX()
        ty = player.node.getY()
        dx = tx - self.node.getX()
        dy = ty - self.node.getY()
        dist = (dx * dx + dy * dy) ** 0.5
        if dist > 0.001:
            self.node.setH(degrees(atan2(-dx, dy)))
            if dist > self.attack_range * 0.8:
                ux, uy = dx / dist, dy / dist
                self.node.setX(self.node.getX() + ux * self.speed * dt)
                self.node.setY(self.node.getY() + uy * self.speed * dt)
        self.attack_cooldown -= dt
        if dist <= self.attack_range and self.attack_cooldown <= 0 and player.alive:
            player.take_damage(self.damage)
            self.attack_cooldown = self.attack_interval
        self.bob_time += dt * self.speed
        self.rig.setZ(abs(sin(self.bob_time * 4.0 + self.phase)) * 0.07)
        if self.flash > 0:
            self.flash -= dt
            self._apply_tint(1.8 if self.flash > 0 else 1.0)

    def take_damage(self, amount):
        if not self.alive:
            return
        self.hp -= amount
        self.flash = 0.09
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
