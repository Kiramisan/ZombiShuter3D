import random
from math import pi, cos, sin, hypot
from config import *


class WaveManager:
    def __init__(self, game):
        self.game = game
        self.wave = 0
        self.state = "idle"
        self.pending = []
        self.spawn_timer = 0.0

    def reset(self):
        self.wave = 0
        self.state = "idle"
        self.pending = []
        self.spawn_timer = 0.0

    def alive_count(self):
        return sum(1 for enemy in self.game.enemies if enemy.alive)

    def start_next_wave(self):
        self.wave += 1
        self.pending = self._build_wave()
        self.spawn_timer = 0.0
        self.state = "spawning"
        self.game.weapon.reserve += WEAPON_RESERVE_PER_WAVE

    def roll_upgrades(self):
        pool = list(UPGRADES)
        random.shuffle(pool)
        return pool[:UPGRADE_CHOICES]

    def _build_wave(self):
        zombie_count = WAVE_BASE_ZOMBIES + WAVE_ZOMBIES_PER_LEVEL * self.wave
        boss_wave = self.wave % BOSS_EVERY_WAVE == 0
        kinds = []
        if boss_wave:
            kinds.append("boss")
            zombie_count = max(3, zombie_count // 2)
        kinds.extend(["zombie"] * zombie_count)
        random.shuffle(kinds)
        player_node = self.game.player.node
        player_pos = (player_node.getX(), player_node.getY())
        return [(kind, self._spawn_pos(player_pos)) for kind in kinds]

    def _spawn_pos(self, player_pos):
        px, py = player_pos
        for _ in range(30):
            angle = random.uniform(0.0, 2.0 * pi)
            radius = random.uniform(26.0, ARENA_RADIUS - 4.0)
            x = px + cos(angle) * radius
            y = py + sin(angle) * radius
            if hypot(x - px, y - py) > 15.0 and hypot(x, y) < ARENA_RADIUS - 3.0:
                return (x, y)
        return (0.0, ARENA_RADIUS - 5.0)

    def update(self, dt):
        if self.state == "spawning":
            self.spawn_timer -= dt
            while self.pending and self.spawn_timer <= 0.0:
                kind, (x, y) = self.pending.pop(0)
                self.game.spawn_enemy(kind, x, y, self.wave)
                self.spawn_timer += WAVE_SPAWN_INTERVAL
            if not self.pending:
                self.state = "combat"
        elif self.state == "combat" and self.alive_count() == 0:
            self.state = "upgrade"
            self.game.on_wave_cleared()
