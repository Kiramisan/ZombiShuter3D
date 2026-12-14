import sys
import time
from math import pi, cos, sin, degrees
from panda3d.core import loadPrcFileData, Fog, WindowProperties
from direct.showbase.ShowBase import ShowBase
from config import *
from meshes import make_box
from player import Player
from weapon import Weapon
from enemy import Enemy
from wave_manager import WaveManager
from hud import HUD


class Game(ShowBase):
    def __init__(self):
        super().__init__()
        props = WindowProperties()
        props.setTitle(WINDOW_TITLE)
        self.win.requestProperties(props)
        base.disableMouse()
        self.camLens.setFov(FIELD_OF_VIEW)
        self.camLens.setNear(0.1)
        self.camLens.setFar(900)
        self._setup_world()
        self.player = Player(self.render)
        self.weapon = Weapon(self.render)
        self.wave_manager = WaveManager(self)
        self.hud = HUD(self.win.getXSize() / self.win.getYSize())
        self.enemies = []
        self.kills = 0
        self.state = "play"
        self.firing = False
        self.current_upgrades = []
        self.speed_bonus = 0.0
        self._last_time = time.time()
        self._prev_pointer = None
        self._accept_input()
        self.taskMgr.add(self._update, "game_update")
        self.wave_manager.start_next_wave()

    def _setup_world(self):
        sky = make_box(self.render, "sky", 600, 600, 600)
        sky.setPos(0, 0, 60)
        sky.setColorScale(0.5, 0.68, 0.9, 1.0)
        ground = make_box(self.render, "ground", (ARENA_RADIUS + 15) * 2,
                          (ARENA_RADIUS + 15) * 2, 1)
        ground.setPos(0, 0, -0.5)
        ground.setColorScale(0.18, 0.28, 0.16, 1.0)
        wall_len = 2.0 * pi * ARENA_RADIUS / 18.0 + 0.5
        for i in range(18):
            angle = 2.0 * pi * i / 18.0
            wall = make_box(self.render, "wall", wall_len, 1.2, 3.5)
            wall.setPos(cos(angle) * ARENA_RADIUS, sin(angle) * ARENA_RADIUS, 1.5)
            wall.setH(degrees(angle) + 90.0)
            wall.setColorScale(0.35, 0.35, 0.4, 1.0)
        fog = Fog("arena_fog")
        fog.setColor(0.55, 0.72, 0.95)
        fog.setExpDensity(0.008)
        self.render.setFog(fog)

    def _accept_input(self):
        for key in ("w", "a", "s", "d", "shift"):
            self.accept(key, self._set_key, [key, True])
            self.accept(key + "-up", self._set_key, [key, False])
        self.accept("mouse1", self._set_firing, [True])
        self.accept("mouse1-up", self._set_firing, [False])
        self.accept("r", self._reload_or_restart)
        self.accept("escape", self._quit)
        for i in range(1, UPGRADE_CHOICES + 1):
            self.accept(str(i), self._choose_upgrade, [i - 1])

    def _set_key(self, key, value):
        self.player.keys[key] = value

    def _set_firing(self, value):
        self.firing = value

    def _reload_or_restart(self):
        if self.state == "gameover":
            self.new_game()
        elif self.state == "play":
            self.weapon.start_reload()

    def _quit(self):
        self.userExit()

    def _choose_upgrade(self, index):
        if self.state != "upgrade" or index >= len(self.current_upgrades):
            return
        self._apply_upgrade(self.current_upgrades[index][0])
        self.hud.hide_upgrades()
        self.state = "play"
        self.wave_manager.start_next_wave()

    def _apply_upgrade(self, upgrade_id):
        if upgrade_id == "speed":
            self.speed_bonus += 0.08
            self.player.speed = self.player.base_speed * (1.0 + self.speed_bonus)
        elif upgrade_id == "heal":
            self.player.hp = min(self.player.max_hp, self.player.hp + 40)
        else:
            self.weapon.apply_upgrade(upgrade_id)

    def spawn_enemy(self, kind, x, y, wave):
        growth = 1.0 + ENEMY_HP_GROWTH * (wave - 1)
        speed_growth = 1.0 + ENEMY_SPEED_GROWTH * (wave - 1)
        if kind == "boss":
            enemy = Enemy(self.render, "boss", x, y,
                          ENEMY_BASE_HP * BOSS_HP_MULT * growth,
                          ENEMY_SPEED * BOSS_SPEED_MULT * speed_growth,
                          ENEMY_DAMAGE * BOSS_DAMAGE_MULT,
                          BOSS_SCALE, BOSS_COLOR, BOSS_RADIUS)
        else:
            enemy = Enemy(self.render, "zombie", x, y,
                          ENEMY_BASE_HP * growth,
                          ENEMY_SPEED * speed_growth,
                          ENEMY_DAMAGE,
                          ZOMBIE_SCALE, ZOMBIE_COLOR, ZOMBIE_RADIUS)
        self.enemies.append(enemy)

    def on_wave_cleared(self):
        self.state = "upgrade"
        self.current_upgrades = self.wave_manager.roll_upgrades()
        self.hud.show_upgrades(self.current_upgrades)

    def _handle_mouse(self):
        width = self.win.getXSize()
        height = self.win.getYSize()
        pointer = self.win.getPointer(0)
        pos = (pointer.getX(), pointer.getY())
        center = (width / 2.0, height / 2.0)
        if self._prev_pointer is None:
            self._prev_pointer = center
            self.win.movePointer(0, int(center[0]), int(center[1]))
            return
        if pos != self._prev_pointer:
            if self.state != "gameover":
                self.player.look(pos[0] - center[0], pos[1] - center[1])
            moved = self.win.movePointer(0, int(center[0]), int(center[1]))
            self._prev_pointer = center if moved else pos

    def _update_enemies(self, dt):
        for enemy in self.enemies:
            enemy.update(dt, self.player)
        for i in range(len(self.enemies)):
            a = self.enemies[i]
            if not a.alive:
                continue
            for j in range(i + 1, len(self.enemies)):
                b = self.enemies[j]
                if not b.alive:
                    continue
                dx = b.node.getX() - a.node.getX()
                dy = b.node.getY() - a.node.getY()
                min_dist = a.hit_radius + b.hit_radius + 0.2
                dist_sq = dx * dx + dy * dy
                if 0.0001 < dist_sq < min_dist * min_dist:
                    dist = dist_sq ** 0.5
                    push = (min_dist - dist) / dist * 0.5
                    a.node.setX(a.node.getX() - dx * push)
                    a.node.setY(a.node.getY() - dy * push)
                    b.node.setX(b.node.getX() + dx * push)
                    b.node.setY(b.node.getY() + dy * push)
        for enemy in list(self.enemies):
            if not enemy.alive:
                if not enemy.counted:
                    enemy.counted = True
                    self.kills += 1
                if enemy.dead_time > 0.6:
                    enemy.node.removeNode()
                    self.enemies.remove(enemy)

    def _update(self, task):
        now = time.time()
        dt = min(0.05, now - self._last_time)
        self._last_time = now
        self._handle_mouse()
        if self.state in ("play", "upgrade"):
            self.player.update(dt)
            self.weapon.update(dt)
        if self.state == "play":
            self.wave_manager.update(dt)
            self._update_enemies(dt)
            if self.firing:
                self.weapon.try_fire(self.player.camera_pos(),
                                     self.player.view_forward(), self.enemies)
            if not self.player.alive:
                self.state = "gameover"
                self.hud.show_gameover(self.kills, self.wave_manager.wave)
        self.hud.update(self)
        return task.cont

    def new_game(self):
        for enemy in self.enemies:
            enemy.node.removeNode()
        self.enemies.clear()
        self.player.reset()
        self.weapon.reset()
        self.wave_manager.reset()
        self.kills = 0
        self.state = "play"
        self.firing = False
        self.current_upgrades = []
        self.speed_bonus = 0.0
        self.hud.hide_upgrades()
        self.hud.hide_gameover()
        self._last_time = time.time()
        self.wave_manager.start_next_wave()


def main():
    if sys.version_info < (3, 12):
        raise SystemExit("Требуется Python 3.12 или новее")
    loadPrcFileData("", (
        "win-size %d %d\n"
        "fullscreen#t\n"
        "sync-video#f\n"
    ) % (WINDOW_WIDTH, WINDOW_HEIGHT))
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
