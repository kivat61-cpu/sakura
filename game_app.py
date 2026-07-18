"""
樱色学园 - 增强版主程序
包含主菜单、存档系统、设置界面、CG画廊
"""
import pygame
import sys
import math
import os

# 导入核心模块
from save_system import SaveManager

# 核心常量（与main.py保持一致）
WIDTH, HEIGHT = 1024, 640
FPS = 60

# 颜色常量
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (48, 48, 48)
LIGHT_GRAY = (200, 200, 200)
PINK = (255, 182, 193)
YELLOW = (255, 220, 100)
BLUE = (70, 130, 200)
GREEN = (100, 180, 100)
PURPLE = (160, 100, 200)
ORANGE = (255, 165, 60)

# 字体（跨平台兼容）
def _load_font_ga(size):
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/system/fonts/DroidSansFallback.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)

FONT_MENU = _load_font_ga(28)
FONT_TITLE = _load_font_ga(42)
FONT_SMALL = _load_font_ga(16)
FONT_SAVE = _load_font_ga(20)


class MenuRenderer:
    """主菜单渲染器"""
    
    @classmethod
    def render_main_menu(cls, surface, selected: int, has_saves: bool):
        surface.fill((15, 15, 35))
        
        # 飘落花瓣动画
        t = pygame.time.get_ticks()
        for i in range(60):
            px = (i * 137 + t // 20) % (WIDTH + 100) - 50
            py = (i * 83 + t // 40) % (HEIGHT + 100) - 50
            size = 3 + (i % 4)
            alpha = 100 + (i % 155)
            s = pygame.Surface((size, size), pygame.SRCALPHA)
            s.fill((255, 182, 193, alpha))
            surface.blit(s, (px, py))
        
        # 标题
        title1 = FONT_TITLE.render("樱 色 学 园", True, PINK)
        title_shadow = FONT_TITLE.render("樱 色 学 园", True, (80, 30, 60))
        sr = title_shadow.get_rect(center=(WIDTH//2+3, 103))
        surface.blit(title_shadow, sr)
        tr = title1.get_rect(center=(WIDTH//2, 100))
        surface.blit(title1, tr)
        
        # 英文副标题
        subtitle = FONT_SMALL.render("~ Sakura Academy ~", True, LIGHT_GRAY)
        sub_rect = subtitle.get_rect(center=(WIDTH//2, 155))
        surface.blit(subtitle, sub_rect)
        
        # 菜单选项
        menu_items = [
            ("开始新游戏", "new_game"),
            ("读取存档", "load_game") if has_saves else ("读取存档", "load_game_disabled"),
            ("CG 画廊", "gallery"),
            ("设置", "settings"),
            ("退出游戏", "quit"),
        ]
        
        for i, (text, action) in enumerate(menu_items):
            is_selected = (i == selected)
            is_disabled = action.endswith("_disabled")
            
            y_pos = 230 + i * 70
            box_width = 360
            box_x = WIDTH // 2 - box_width // 2
            
            if is_disabled:
                color = DARK_GRAY
                border = GRAY
            elif is_selected:
                color = (60, 50, 80)
                border = YELLOW
            else:
                color = (30, 30, 50)
                border = LIGHT_GRAY
            
            # 像素边框
            box = pygame.Rect(box_x, y_pos, box_width, 50)
            pygame.draw.rect(surface, color, box, border_radius=4)
            pygame.draw.rect(surface, border, box, 3, border_radius=4)
            
            # 文字
            text_color = YELLOW if is_selected else (LIGHT_GRAY if is_disabled else WHITE)
            text_surf = FONT_MENU.render(text, True, text_color)
            text_rect = text_surf.get_rect(center=(WIDTH//2, y_pos + 25))
            surface.blit(text_surf, text_rect)
        
        # 版本信息
        ver_text = FONT_SMALL.render("v1.0 · Marvis Studio", True, GRAY)
        surface.blit(ver_text, (WIDTH - 200, HEIGHT - 30))
    
    @classmethod
    def render_save_menu(cls, surface, selected: int, saves: list, mode: str = "save"):
        surface.fill((15, 15, 35))
        
        title = "存档" if mode == "save" else "读档"
        title_surf = FONT_TITLE.render(f"—— {title} ——", True, YELLOW)
        title_rect = title_surf.get_rect(center=(WIDTH//2, 45))
        surface.blit(title_surf, title_rect)
        
        # 存档槽位网格
        cols = 4
        slot_width = 220
        slot_height = 110
        start_x = (WIDTH - cols * slot_width - (cols - 1) * 20) // 2
        start_y = 100
        
        for i in range(20):
            col = i % cols
            row = i // cols
            x = start_x + col * (slot_width + 20)
            y = start_y + row * (slot_height + 15)
            
            is_selected = (i == selected)
            
            # 槽位背景
            bg_color = (50, 50, 80) if is_selected else (25, 25, 45)
            border = YELLOW if is_selected else GRAY
            
            slot_rect = pygame.Rect(x, y, slot_width, slot_height)
            pygame.draw.rect(surface, bg_color, slot_rect, border_radius=4)
            pygame.draw.rect(surface, border, slot_rect, 2, border_radius=4)
            
            # 编号
            num_surf = FONT_SAVE.render(f"槽位 {i+1:02d}", True, LIGHT_GRAY)
            surface.blit(num_surf, (x + 8, y + 5))
            
            # 存档信息
            if saves[i]:
                sd = saves[i]
                time_surf = FONT_SMALL.render(sd.timestamp, True, WHITE)
                surface.blit(time_surf, (x + 8, y + 30))
                
                label_surf = FONT_SMALL.render(f"进度: {sd.label}", True, LIGHT_GRAY)
                surface.blit(label_surf, (x + 8, y + 50))
                
                if sd.description:
                    desc = sd.description[:18] + "..." if len(sd.description) > 18 else sd.description
                    desc_surf = FONT_SMALL.render(desc, True, PINK)
                    surface.blit(desc_surf, (x + 8, y + 68))
            else:
                empty_surf = FONT_SMALL.render("—— 空 ——", True, GRAY)
                empty_rect = empty_surf.get_rect(center=(x + slot_width//2, y + slot_height//2))
                surface.blit(empty_surf, empty_rect)
        
        # 操作提示
        hint = "↑↓←→ 选择  ENTER 确认  ESC 返回" if mode == "load" else "↑↓←→ 选择  ENTER 存档  ESC 返回"
        hint_surf = FONT_SMALL.render(hint, True, LIGHT_GRAY)
        surface.blit(hint_surf, (WIDTH//2 - 150, HEIGHT - 30))
    
    @classmethod
    def render_settings(cls, surface, selected: int, text_speed: int):
        surface.fill((15, 15, 35))
        
        title_surf = FONT_TITLE.render("—— 设置 ——", True, YELLOW)
        title_rect = title_surf.get_rect(center=(WIDTH//2, 60))
        surface.blit(title_surf, title_rect)
        
        settings = [
            ("文字速度", f"{'慢' if text_speed == 1 else '中' if text_speed == 2 else '快'}", 0),
            ("自动播放", "关", 1),
            ("跳过已读", "关", 2),
            ("返回主菜单", "", 3),
        ]
        
        for i, (name, value, _) in enumerate(settings):
            y = 180 + i * 70
            is_sel = (i == selected)
            
            box = pygame.Rect(WIDTH//2 - 250, y, 500, 50)
            bg = (50, 50, 80) if is_sel else (25, 25, 45)
            border = YELLOW if is_sel else GRAY
            pygame.draw.rect(surface, bg, box, border_radius=4)
            pygame.draw.rect(surface, border, box, 2, border_radius=4)
            
            name_surf = FONT_MENU.render(name, True, WHITE if is_sel else LIGHT_GRAY)
            surface.blit(name_surf, (WIDTH//2 - 230, y + 10))
            
            if value:
                val_surf = FONT_MENU.render(value, True, YELLOW if is_sel else WHITE)
                surface.blit(val_surf, (WIDTH//2 + 130, y + 10))
        
        hint_surf = FONT_SMALL.render("↑↓ 选择  ←→ 调整  ENTER 确认  ESC 返回", True, LIGHT_GRAY)
        surface.blit(hint_surf, (WIDTH//2 - 180, HEIGHT - 30))
    
    @classmethod
    def render_gallery(cls, surface, selected: int, unlocked: set):
        surface.fill((15, 15, 35))
        
        title_surf = FONT_TITLE.render("—— CG 画廊 ——", True, YELLOW)
        title_rect = title_surf.get_rect(center=(WIDTH//2, 40))
        surface.blit(title_surf, title_rect)
        
        cg_list = [
            ("雨萱·真心相印", "ending_yuxuan_good", "达成雨萱好结局解锁"),
            ("雨萱·未竟之言", "ending_yuxuan_normal", "达成雨萱普通结局解锁"),
            ("雨萱·错失韶华", "ending_yuxuan_bad", "达成雨萱坏结局解锁"),
            ("苏瑾·冰山融化", "ending_sujin_good", "达成苏瑾好结局解锁"),
            ("苏瑾·平行线", "ending_sujin_normal", "达成苏瑾普通结局解锁"),
            ("苏瑾·永不融化", "ending_sujin_bad", "达成苏瑾坏结局解锁"),
            ("千寻·命运红线", "ending_qianxun_good", "达成千寻好结局解锁"),
            ("千寻·恩人之谜", "ending_qianxun_normal", "达成千寻普通结局解锁"),
            ("千寻·擦肩而过", "ending_qianxun_bad", "达成千寻坏结局解锁"),
        ]
        
        cols = 3
        for i, (title, key, desc) in enumerate(cg_list):
            col = i % cols
            row = i // cols
            x = 80 + col * 310
            y = 110 + row * 170
            
            is_sel = (i == selected)
            is_unlocked = key in unlocked
            
            box = pygame.Rect(x, y, 270, 140)
            if is_unlocked:
                pygame.draw.rect(surface, (30, 50, 30), box, border_radius=4)
                pygame.draw.rect(surface, GREEN if is_sel else GRAY, box, 3, border_radius=4)
            else:
                pygame.draw.rect(surface, (30, 30, 30), box, border_radius=4)
                pygame.draw.rect(surface, GRAY, box, 2, border_radius=4)
            
            cg_title = FONT_SAVE.render(title if is_unlocked else "???", True, 
                                        WHITE if is_unlocked else DARK_GRAY)
            surface.blit(cg_title, (x + 15, y + 15))
            
            desc_text = desc if is_unlocked else "尚未解锁"
            desc_surf = FONT_SMALL.render(desc_text, True, LIGHT_GRAY if is_unlocked else GRAY)
            surface.blit(desc_surf, (x + 15, y + 55))
            
            if is_unlocked:
                stamp = FONT_SMALL.render("已解锁", True, GREEN)
                surface.blit(stamp, (x + 180, y + 110))
        
        hint = FONT_SMALL.render("↑↓←→ 浏览  ESC 返回", True, LIGHT_GRAY)
        surface.blit(hint, (WIDTH//2 - 100, HEIGHT - 30))
    
    @classmethod
    def render_pause_menu(cls, surface, selected: int):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        title_surf = FONT_TITLE.render("—— 暂停 ——", True, YELLOW)
        title_rect = title_surf.get_rect(center=(WIDTH//2, 150))
        surface.blit(title_surf, title_rect)
        
        items = ["继续游戏", "存档", "读档", "返回标题画面"]
        for i, text in enumerate(items):
            y = 250 + i * 60
            is_sel = (i == selected)
            
            box = pygame.Rect(WIDTH//2 - 200, y, 400, 45)
            bg = (50, 50, 80) if is_sel else (25, 25, 45)
            border = YELLOW if is_sel else GRAY
            pygame.draw.rect(surface, bg, box, border_radius=4)
            pygame.draw.rect(surface, border, box, 2, border_radius=4)
            
            text_surf = FONT_MENU.render(text, True, YELLOW if is_sel else WHITE)
            text_rect = text_surf.get_rect(center=(WIDTH//2, y + 22))
            surface.blit(text_surf, text_rect)


class EnhancedGame:
    """增强版游戏管理器"""
    
    def __init__(self):
        from main import Game
        self.core_game = Game()
        self.save_manager = SaveManager()
        self.screen = pygame.display.get_surface()
        
        # 菜单状态
        self.menu_state = "main"  # main, save, load, settings, gallery, pause
        self.menu_selected = 0
        self.saves = []
        self.text_speed = 2
        self.unlocked_cgs = set()
        
        # 加载已解锁CG
        self.load_cg_data()
        self._load_config()
    
    def _load_config(self):
        cfg_path = os.path.join(os.path.dirname(__file__), "saves", "config.json")
        if os.path.exists(cfg_path):
            try:
                with open(cfg_path, "r") as f:
                    cfg = json.load(f)
                    self.text_speed = cfg.get("text_speed", 2)
            except:
                pass
    
    def _save_config(self):
        cfg_path = os.path.join(os.path.dirname(__file__), "saves", "config.json")
        os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
        try:
            with open(cfg_path, "w") as f:
                json.dump({"text_speed": self.text_speed}, f, indent=2)
        except:
            pass
    
    def load_cg_data(self):
        cg_path = os.path.join(os.path.dirname(__file__), "saves", "unlocked_cgs.json")
        if os.path.exists(cg_path):
            try:
                with open(cg_path, "r") as f:
                    self.unlocked_cgs = set(json.load(f))
            except:
                self.unlocked_cgs = set()
    
    def save_cg_data(self):
        cg_path = os.path.join(os.path.dirname(__file__), "saves", "unlocked_cgs.json")
        with open(cg_path, "w") as f:
            json.dump(list(self.unlocked_cgs), f)
    
    def unlock_cg(self, cg_key):
        if cg_key not in self.unlocked_cgs:
            self.unlocked_cgs.add(cg_key)
            self.save_cg_data()
    
    def run(self):
        clock = pygame.time.Clock()
        running = True
        last_bg = None
        
        while running:
            for event in pygame.event.get():
                running = self.handle_event(event)
            
            if self.core_game.state == "title":
                self.render_main_menu()
            elif self.core_game.state == "playing":
                current_bg = self.core_game.background_name
                if last_bg is None:
                    last_bg = current_bg
                
                if self.menu_state == "pause":
                    self.core_game.render(self.screen)
                    MenuRenderer.render_pause_menu(self.screen, self.menu_selected)
                elif self.menu_state == "save":
                    MenuRenderer.render_save_menu(self.screen, self.menu_selected, self.saves, "save")
                elif self.menu_state == "load":
                    MenuRenderer.render_save_menu(self.screen, self.menu_selected, self.saves, "load")
                elif self.menu_state == "gallery":
                    MenuRenderer.render_gallery(self.screen, self.menu_selected, self.unlocked_cgs)
                else:
                    self.core_game.update()
                    self.core_game.render(self.screen)
                
                last_bg = current_bg
            
            pygame.display.flip()
            clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
    
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.menu_state == "main":
                return False
            elif self.menu_state == "pause":
                self.menu_state = "game"
                return True
            elif self.menu_state in ("save", "load", "settings", "gallery"):
                self.menu_state = "pause"
                self.menu_selected = 0
                return True
        
        # 主菜单处理
        if self.core_game.state == "title" or self.menu_state == "main":
            return self.handle_main_menu(event)
        
        # 暂停菜单
        if self.menu_state == "pause":
            return self.handle_pause_menu(event)
        
        # 存档菜单
        if self.menu_state == "save":
            return self.handle_save_menu(event)
        
        # 读档菜单
        if self.menu_state == "load":
            return self.handle_load_menu(event)
        
        # 设置
        if self.menu_state == "settings":
            return self.handle_settings(event)
        
        # 画廊
        if self.menu_state == "gallery":
            return self.handle_gallery(event)
        
        # 游戏中的事件
        if self.menu_state == "game":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.menu_state = "pause"
                    self.menu_selected = 0
                    return True
            
            result = self.core_game.handle_event(event)
            
            # 检测结局场景，解锁CG
            scene = self.core_game.scene_manager.current_scene
            if scene and scene.label.startswith("ending_"):
                self.unlock_cg(scene.label)
                self.save_cg_data()
            
            return result
        
        return True
    
    def handle_main_menu(self, event):
        if event.type != pygame.KEYDOWN:
            return True
        
        items_count = 4  # 主菜单共5项 (0-4)
        has_saves = self.save_manager.has_saves()
        
        if event.key == pygame.K_UP:
            self.menu_selected = (self.menu_selected - 1) % items_count
        elif event.key == pygame.K_DOWN:
            self.menu_selected = (self.menu_selected + 1) % items_count
        elif event.key == pygame.K_RETURN:
            if self.menu_selected == 0:  # 新游戏
                self.core_game.start_game()
                self.menu_state = "game"
            elif self.menu_selected == 1:  # 读取存档
                if has_saves:
                    self.saves = self.save_manager.list_saves()
                    self.menu_state = "load"
                    self.menu_selected = 0
            elif self.menu_selected == 2:  # CG画廊
                self.menu_state = "gallery"
                self.menu_selected = 0
            elif self.menu_selected == 3:  # 设置
                self.menu_state = "settings"
                self.menu_selected = 0
            elif self.menu_selected == 4:  # 退出
                return False
        
        return True
    
    def handle_pause_menu(self, event):
        if event.type != pygame.KEYDOWN:
            return True
        
        if event.key == pygame.K_UP:
            self.menu_selected = (self.menu_selected - 1) % 4
        elif event.key == pygame.K_DOWN:
            self.menu_selected = (self.menu_selected + 1) % 4
        elif event.key == pygame.K_RETURN:
            if self.menu_selected == 0:  # 继续
                self.menu_state = "game"
            elif self.menu_selected == 1:  # 存档
                self.saves = self.save_manager.list_saves()
                self.menu_state = "save"
                self.menu_selected = 0
            elif self.menu_selected == 2:  # 读档
                self.saves = self.save_manager.list_saves()
                self.menu_state = "load"
                self.menu_selected = 0
            elif self.menu_selected == 3:  # 返回标题
                self.core_game.state = "title"
                self.menu_state = "main"
                self.menu_selected = 0
        
        return True
    
    def handle_save_menu(self, event):
        if event.type != pygame.KEYDOWN:
            return True
        
        cols = 4
        total = 20
        
        if event.key == pygame.K_UP:
            self.menu_selected = (self.menu_selected - cols) % total
        elif event.key == pygame.K_DOWN:
            self.menu_selected = (self.menu_selected + cols) % total
        elif event.key == pygame.K_LEFT:
            self.menu_selected = (self.menu_selected - 1) % total
        elif event.key == pygame.K_RIGHT:
            self.menu_selected = (self.menu_selected + 1) % total
        elif event.key == pygame.K_RETURN:
            from main import CHARACTERS
            self.save_manager.save(
                self.menu_selected, 
                self.core_game.scene_manager,
                CHARACTERS,
                f"进度存档 {self.menu_selected+1}"
            )
            self.saves = self.save_manager.list_saves()
        
        return True
    
    def handle_load_menu(self, event):
        if event.type != pygame.KEYDOWN:
            return True
        
        cols = 4
        total = 20
        
        if event.key == pygame.K_UP:
            self.menu_selected = (self.menu_selected - cols) % total
        elif event.key == pygame.K_DOWN:
            self.menu_selected = (self.menu_selected + cols) % total
        elif event.key == pygame.K_LEFT:
            self.menu_selected = (self.menu_selected - 1) % total
        elif event.key == pygame.K_RIGHT:
            self.menu_selected = (self.menu_selected + 1) % total
        elif event.key == pygame.K_RETURN:
            if self.saves[self.menu_selected]:
                from main import CHARACTERS
                self.save_manager.load(self.menu_selected, self.core_game.scene_manager, CHARACTERS)
                self.menu_state = "game"
                self.core_game.state = "playing"
        
        return True
    
    def handle_settings(self, event):
        if event.type != pygame.KEYDOWN:
            return True
        
        if event.key == pygame.K_UP:
            self.menu_selected = (self.menu_selected - 1) % 4
        elif event.key == pygame.K_DOWN:
            self.menu_selected = (self.menu_selected + 1) % 4
        elif event.key == pygame.K_LEFT:
            if self.menu_selected == 0:
                self.text_speed = max(1, self.text_speed - 1)
                self.core_game.scene_manager.text_speed = self.text_speed
                self._save_config()
        elif event.key == pygame.K_RIGHT:
            if self.menu_selected == 0:
                self.text_speed = min(3, self.text_speed + 1)
                self.core_game.scene_manager.text_speed = self.text_speed
                self._save_config()
        elif event.key == pygame.K_RETURN:
            if self.menu_selected == 3:
                self.menu_state = "main"
                self.core_game.state = "title"
                self.menu_selected = 0
        
        return True
    
    def handle_gallery(self, event):
        if event.type != pygame.KEYDOWN:
            return True
        
        cols = 3
        total = 9
        
        if event.key == pygame.K_UP:
            self.menu_selected = (self.menu_selected - cols) % total
        elif event.key == pygame.K_DOWN:
            self.menu_selected = (self.menu_selected + cols) % total
        elif event.key == pygame.K_LEFT:
            self.menu_selected = (self.menu_selected - 1) % total
        elif event.key == pygame.K_RIGHT:
            self.menu_selected = (self.menu_selected + 1) % total
        elif event.key == pygame.K_ESCAPE:
            self.menu_state = "main"
            self.menu_selected = 0
        
        return True
    
    def render_main_menu(self):
        has_saves = self.save_manager.has_saves()
        MenuRenderer.render_main_menu(self.screen, self.menu_selected, has_saves)


def main():
    import json
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("樱色学园 - Sakura Academy v1.0")
    
    game = EnhancedGame()
    game.run()


if __name__ == "__main__":
    main()
