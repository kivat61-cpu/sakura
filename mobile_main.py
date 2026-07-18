"""
樱色学园 - Android移动端适配版
策略：在1024x640内部画布渲染，再缩放至全屏。触屏操作。
"""
import os, sys, pygame

pygame.init()

# 获取真实屏幕尺寸，强制横屏
info = pygame.display.Info()
raw_w, raw_h = info.current_w, info.current_h
if raw_w < raw_h:
    raw_w, raw_h = raw_h, raw_w

REAL_W, REAL_H = raw_w, raw_h
REAL_SCREEN = pygame.display.set_mode((REAL_W, REAL_H), pygame.FULLSCREEN)
pygame.display.set_caption("樱色学园")

# 内部画布（保持 1024x640，与 PC 版坐标一致）
CANVAS_W, CANVAS_H = 1024, 640
CANVAS = pygame.Surface((CANVAS_W, CANVAS_H))

SCALE = min(REAL_W / CANVAS_W, REAL_H / CANVAS_H)
DRAW_W = int(CANVAS_W * SCALE)
DRAW_H = int(CANVAS_H * SCALE)
DRAW_X = (REAL_W - DRAW_W) // 2
DRAW_Y = (REAL_H - DRAW_H) // 2

def screen_to_canvas(x, y):
    return int((x - DRAW_X) / SCALE), int((y - DRAW_Y) / SCALE)

# 将画布注入 game_core（原 main.py），让所有现有渲染代码直接工作
os.environ["MOBILE_MODE"] = "1"
import game_core
game_core.SCREEN = CANVAS
game_core.WIDTH = CANVAS_W
game_core.HEIGHT = CANVAS_H
from game_core import Game, CHARACTERS, BackgroundRenderer, CharacterRenderer, UIRenderer, ParticleManager, SceneManager, setup_scenes
from save_system import SaveManager

# ============ 虚拟按钮（绘制在 CANVAS 上） ============
class MobileButtons:
    def __init__(self):
        bw, bh, mg = 64, 26, 6
        x = CANVAS_W - (bw + mg) * 3
        self.btns = [
            {"label": "菜单", "action": "menu", "rect": pygame.Rect(x, 4, bw, bh)},
            {"label": "快存", "action": "save", "rect": pygame.Rect(x+(bw+mg), 4, bw, bh)},
            {"label": "快读", "action": "load", "rect": pygame.Rect(x+(bw+mg)*2, 4, bw, bh)},
        ]
        self.tap_zone = pygame.Rect(80, CANVAS_H-150, CANVAS_W-160, 140)
    
    def hit(self, cx, cy):
        for b in self.btns:
            if b["rect"].collidepoint(cx, cy):
                return b["action"]
        if self.tap_zone.collidepoint(cx, cy):
            return "advance"
        return None
    
    def render(self, surf):
        bar = pygame.Surface((CANVAS_W, 34), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 70))
        surf.blit(bar, (0, 0))
        f = pygame.font.Font(None, 18)
        for b in self.btns:
            pygame.draw.rect(surf, (60, 120, 190), b["rect"], border_radius=4)
            t = f.render(b["label"], True, (255, 255, 255))
            surf.blit(t, t.get_rect(center=b["rect"].center))

# ============ 全局状态 ============
_state = "title"
_menu_sel = 0
_save_mgr = SaveManager()
_game = None
_toast = ""
_toast_timer = 0

def init_game():
    global _game
    _game = Game()
    _game.scene_manager = SceneManager()
    _game.particles = ParticleManager()
    _game.background_name = "cherry_blossom"
    setup_scenes(_game.scene_manager)

def handle_touch(cx, cy):
    global _state, _menu_sel, _toast, _toast_timer
    btn = MobileButtons().hit(cx, cy)
    
    if btn == "menu":
        _state = "menu" if _state == "playing" else "playing"
        _menu_sel = 0
        return
    elif btn == "save":
        if _state == "playing" and _game:
            _save_mgr.save(0, _game.scene_manager, CHARACTERS)
            _toast, _toast_timer = "已快速存档", 90
        return
    elif btn == "load":
        if _state == "playing" and _game:
            if _save_mgr.load(0, _game.scene_manager, CHARACTERS):
                _toast, _toast_timer = "已快速读档", 90
            else:
                _toast, _toast_timer = "无快速存档", 90
        return
    
    if _state == "title":
        init_game()
        _state = "playing"
    
    elif _state == "playing" and btn == "advance" and _game:
        cur = _game.scene_manager.current_scene
        if cur and cur.label == "ending_credits":
            _state, _game = "title", None
        elif cur:
            _game.scene_manager.advance()
    
    elif _state == "menu":
        items = ["继续游戏", "存档", "读档", "返回标题"]
        menu_y = CANVAS_H // 3
        idx = (cy - menu_y) // 40
        if 0 <= idx < 4:
            _menu_sel = idx
            if idx == 0:
                _state = "playing"
            elif idx == 3:
                _state, _game = "title", None

def render_menu_overlay(surf):
    s = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
    s.fill((0, 0, 0, 180))
    surf.blit(s, (0, 0))
    f1 = pygame.font.Font(None, 36)
    f2 = pygame.font.Font(None, 24)
    cx, cy = CANVAS_W//2, CANVAS_H//3
    t = f1.render("菜 单", True, (255, 220, 100))
    surf.blit(t, t.get_rect(center=(cx, cy-50)))
    for i, item in enumerate(["继续游戏", "存档", "读档", "返回标题"]):
        c = (255, 182, 193) if i == _menu_sel else (200, 200, 200)
        tx = f2.render(item, True, c)
        surf.blit(tx, tx.get_rect(center=(cx, cy + i*40)))

def render_title_screen(surf):
    s = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
    s.fill((0, 0, 0, 200))
    surf.blit(s, (0, 0))
    t1 = pygame.font.Font(None, 48).render("樱 色 学 园", True, (255, 182, 193))
    surf.blit(t1, t1.get_rect(center=(CANVAS_W//2, CANVAS_H//3-20)))
    t2 = pygame.font.Font(None, 22).render("轻触屏幕开始", True, (180, 180, 180))
    surf.blit(t2, t2.get_rect(center=(CANVAS_W//2, CANVAS_H//2+20)))

def render_toast(surf):
    global _toast_timer
    if _toast_timer > 0:
        f = pygame.font.Font(None, 20)
        t = f.render(_toast, True, (255, 255, 255))
        tr = t.get_rect(center=(CANVAS_W//2, 60))
        bg = pygame.Surface((tr.w+20, tr.h+10), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        surf.blit(bg, (tr.x-10, tr.y-5))
        surf.blit(t, tr)
        _toast_timer -= 1

# ============ 主循环 ============
def main_loop():
    global _state
    clock = pygame.time.Clock()
    buttons = MobileButtons()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                cx, cy = screen_to_canvas(event.pos[0], event.pos[1])
                handle_touch(cx, cy)
            elif event.type == pygame.FINGERDOWN:
                fx, fy = int(event.x*REAL_W), int(event.y*REAL_H)
                cx, cy = screen_to_canvas(fx, fy)
                handle_touch(cx, cy)
        
        CANVAS.fill((0, 0, 0))
        
        if _state == "playing" and _game:
            cur = _game.scene_manager.current_scene
            if cur:
                BackgroundRenderer.render(CANVAS, _game.background_name)
                if cur.character:
                    CharacterRenderer.render(CANVAS, cur.character, cur.char_expression, 220, 70)
                if cur.dialogue:
                    UIRenderer.render_dialogue_box(CANVAS, cur.dialogue, cur.speaker)
                if cur.choices:
                    UIRenderer.render_choices(CANVAS, cur.choices, _game.scene_manager.choice_index)
            _game.particles.update()
            _game.particles.render(CANVAS)
            render_toast(CANVAS)
        
        elif _state == "title":
            BackgroundRenderer.render(CANVAS, "cherry_blossom")
            render_title_screen(CANVAS)
        
        elif _state == "menu" and _game:
            cur = _game.scene_manager.current_scene
            if cur:
                BackgroundRenderer.render(CANVAS, _game.background_name)
                if cur.character:
                    CharacterRenderer.render(CANVAS, cur.character, cur.char_expression, 220, 70)
                if cur.dialogue:
                    UIRenderer.render_dialogue_box(CANVAS, cur.dialogue, cur.speaker)
            render_menu_overlay(CANVAS)
        
        buttons.render(CANVAS)
        
        # 缩放到全屏
        scaled = pygame.transform.smoothscale(CANVAS, (DRAW_W, DRAW_H))
        REAL_SCREEN.fill((0, 0, 0))
        REAL_SCREEN.blit(scaled, (DRAW_X, DRAW_Y))
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    main_loop()
