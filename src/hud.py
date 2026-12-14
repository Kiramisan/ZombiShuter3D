from panda3d.core import TextNode
from direct.gui.OnscreenText import OnscreenText
from config import *


class HUD:
    def __init__(self, aspect):
        self.font = self._load_font()
        left = -aspect * 0.94
        right = aspect * 0.94
        self.health = OnscreenText(text="", pos=(left, 0.88), scale=0.055,
                                   fg=(1.0, 0.35, 0.35, 1), align=TextNode.ALeft,
                                   parent=base.aspect2d, font=self.font, mayChange=True)
        self.wave = OnscreenText(text="", pos=(0, 0.92), scale=0.07,
                                 fg=(1, 1, 1, 1), align=TextNode.ACenter,
                                 parent=base.aspect2d, font=self.font, mayChange=True)
        self.kills = OnscreenText(text="", pos=(right, 0.88), scale=0.055,
                                  fg=(1, 1, 1, 1), align=TextNode.ARight,
                                  parent=base.aspect2d, font=self.font, mayChange=True)
        self.ammo = OnscreenText(text="", pos=(right, 0.82), scale=0.05,
                                 fg=(0.4, 1.0, 0.5, 1), align=TextNode.ARight,
                                 parent=base.aspect2d, font=self.font, mayChange=True)
        self.hint = OnscreenText(
            text="WASD - движение | Мышь - обзор | ЛКМ - огонь | Shift - бег | R - перезарядка | Esc - выход",
            pos=(0, -0.95), scale=0.038, fg=(0.8, 0.8, 0.8, 1),
            align=TextNode.ACenter, parent=base.aspect2d, font=self.font, mayChange=False)
        self.upgrade_title = OnscreenText(text="", pos=(0, 0.6), scale=0.075,
                                          fg=(1, 0.9, 0.3, 1), align=TextNode.ACenter,
                                          parent=base.aspect2d, font=self.font, mayChange=True)
        self.upgrade_lines = []
        for i in range(UPGRADE_CHOICES):
            self.upgrade_lines.append(OnscreenText(
                text="", pos=(0, 0.38 - i * 0.13), scale=0.055,
                fg=(1, 1, 1, 1), bg=(0, 0, 0, 0.55), align=TextNode.ACenter,
                parent=base.aspect2d, font=self.font, mayChange=True))
        for line in self.upgrade_lines:
            line.hide()
        self.upgrade_title.hide()
        self.over_title = OnscreenText(text="", pos=(0, 0.35), scale=0.14,
                                       fg=(1, 0.2, 0.2, 1), align=TextNode.ACenter,
                                       parent=base.aspect2d, font=self.font, mayChange=True)
        self.over_stats = OnscreenText(text="", pos=(0, 0.05), scale=0.06,
                                       fg=(1, 1, 1, 1), align=TextNode.ACenter,
                                       parent=base.aspect2d, font=self.font, mayChange=True)
        self.over_title.hide()
        self.over_stats.hide()

    def _load_font(self):
        try:
            return base.loader.loadFont("/c/Windows/Fonts/arial.ttf")
        except Exception:
            return None

    def update(self, game):
        player = game.player
        weapon = game.weapon
        self.health.setText("HP  %d / %d" % (int(player.hp), player.max_hp))
        self.wave.setText("ВОЛНА %d" % game.wave_manager.wave)
        self.kills.setText("Убийства: %d" % game.kills)
        if weapon.reloading:
            self.ammo.setText("%d | %d   [ПЕРЕЗАРЯДКА]" % (weapon.ammo, weapon.reserve))
        else:
            self.ammo.setText("%d | %d" % (weapon.ammo, weapon.reserve))

    def show_upgrades(self, options):
        self.upgrade_title.setText("ВОЛНА ЗАЧИЩЕНА - ВЫБЕРИТЕ УЛУЧШЕНИЕ [1/2/3]")
        self.upgrade_title.show()
        for i, (_, desc) in enumerate(options):
            self.upgrade_lines[i].setText("[%d] %s" % (i + 1, desc))
            self.upgrade_lines[i].show()

    def hide_upgrades(self):
        self.upgrade_title.hide()
        for line in self.upgrade_lines:
            line.hide()

    def show_gameover(self, kills, wave):
        self.over_title.setText("ИГРА ОКОНЧЕНА")
        self.over_stats.setText(
            "Волна: %d    Убийства: %d\n[R] - начать заново    [Esc] - выход" % (wave, kills))
        self.over_title.show()
        self.over_stats.show()

    def hide_gameover(self):
        self.over_title.hide()
        self.over_stats.hide()
