from panda3d.core import LineSegs, Vec3
from config import *


class Weapon:
    def __init__(self, parent):
        self.parent = parent
        self.base_stats = {
            "damage": WEAPON_DAMAGE,
            "interval": WEAPON_FIRE_INTERVAL,
            "mag": WEAPON_MAG_SIZE,
            "reload": WEAPON_RELOAD_TIME,
        }
        self.reset()

    def reset(self):
        self.damage = self.base_stats["damage"]
        self.interval = self.base_stats["interval"]
        self.mag_size = self.base_stats["mag"]
        self.reload_time = self.base_stats["reload"]
        self.cooldown = 0.0
        self.ammo = self.mag_size
        self.reserve = WEAPON_RESERVE_START
        self.reloading = False
        self.reload_left = 0.0
        self.tracers = []

    def update(self, dt):
        self.cooldown = max(0.0, self.cooldown - dt)
        for tracer in self.tracers:
            tracer["ttl"] -= dt
            if tracer["ttl"] <= 0:
                tracer["node"].removeNode()
        self.tracers = [t for t in self.tracers if t["ttl"] > 0]
        if self.reloading:
            self.reload_left -= dt
            if self.reload_left <= 0:
                needed = self.mag_size - self.ammo
                taken = min(needed, self.reserve)
                self.ammo += taken
                self.reserve -= taken
                self.reloading = False

    def start_reload(self):
        if self.reloading or self.ammo >= self.mag_size or self.reserve <= 0:
            return
        self.reloading = True
        self.reload_left = self.reload_time

    def try_fire(self, cam_pos, cam_fwd, enemies):
        if self.reloading or self.cooldown > 0.0:
            if self.ammo <= 0 and self.reserve > 0:
                self.start_reload()
            return None
        if self.ammo <= 0:
            self.start_reload()
            return None
        self.cooldown = self.interval
        self.ammo -= 1
        best = None
        best_t = WEAPON_RANGE
        for enemy in enemies:
            if not enemy.alive:
                continue
            target = Vec3(enemy.node.getX(), enemy.node.getY(),
                          enemy.node.getZ()) + enemy.aim_offset
            rel = target - cam_pos
            along = rel.dot(cam_fwd)
            if along < 0.5 or along > WEAPON_RANGE:
                continue
            perp_sq = rel.lengthSquared() - along * along
            hit_r = enemy.hit_radius + 0.35
            if perp_sq <= hit_r * hit_r and along < best_t:
                best_t = along
                best = enemy
        if best is not None:
            best.take_damage(self.damage)
            end = cam_pos + cam_fwd * best_t
        else:
            end = cam_pos + cam_fwd * WEAPON_RANGE
        self._spawn_tracer(cam_pos + cam_fwd * 0.7, end)
        return best

    def _spawn_tracer(self, start, end):
        segs = LineSegs()
        segs.moveTo(start)
        segs.drawTo(end)
        tracer = self.parent.attachNewNode(segs.create())
        tracer.setTwoSided(True)
        tracer.setColorScale(1.0, 0.85, 0.25, 1.0)
        tracer.setDepthTest(False)
        tracer.setDepthWrite(False)
        self.tracers.append({"node": tracer, "ttl": 0.07})

    def apply_upgrade(self, upgrade_id):
        if upgrade_id == "damage":
            self.damage *= 1.2
        elif upgrade_id == "firerate":
            self.interval *= 0.85
        elif upgrade_id == "mag":
            self.mag_size += 8
            self.ammo = self.mag_size
            self.reserve += 24
        elif upgrade_id == "reload":
            self.reload_time *= 0.8
        elif upgrade_id == "reserve":
            self.reserve += 90
