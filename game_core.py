"""
像素风现代都市校园恋爱Galgame - 「樱色学园」
Pygame实现，像素画风视觉小说
"""

import pygame
import os
import sys
import math
import random
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Callable

# ============ 初始化 ============
pygame.init()
WIDTH, HEIGHT = 1024, 640
# 移动端模式下不创建独立窗口（由 mobile_main.py 负责屏幕初始化）
if os.environ.get("MOBILE_MODE") != "1":
    SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("樱色学园 - Sakura Academy")
else:
    SCREEN = pygame.Surface((WIDTH, HEIGHT))  # 占位，后续被 mobile_main 替换
CLOCK = pygame.time.Clock()
FPS = 60

# ============ 颜色常量 ============
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (48, 48, 48)
LIGHT_GRAY = (200, 200, 200)
CREAM = (255, 248, 230)
PINK = (255, 182, 193)
DEEP_PINK = (255, 105, 180)
RED = (220, 60, 60)
BLUE = (70, 130, 200)
LIGHT_BLUE = (173, 216, 230)
GREEN = (100, 180, 100)
YELLOW = (255, 220, 100)
ORANGE = (255, 165, 60)
PURPLE = (160, 100, 200)
BROWN = (139, 90, 43)
SKIN = (255, 218, 185)
HAIR_BLACK = (40, 40, 50)
HAIR_BROWN = (101, 67, 33)
HAIR_SILVER = (192, 192, 210)
HAIR_RED = (180, 60, 40)

# ============ 粒子效果系统 ============
class ParticleManager:
    """樱花飘落等粒子效果"""
    def __init__(self):
        self.particles = []
        self.timer = 0
    
    def spawn(self, count=1):
        import random
        for _ in range(count):
            self.particles.append({
                "x": random.randint(0, WIDTH),
                "y": random.randint(-50, -10),
                "vx": random.uniform(-0.3, 0.3),
                "vy": random.uniform(0.5, 2.0),
                "size": random.randint(3, 8),
                "alpha": random.randint(120, 220),
                "rotation": random.uniform(0, 360),
                "rot_speed": random.uniform(-2, 2),
                "wobble": random.uniform(0, math.pi * 2),
                "wobble_speed": random.uniform(0.008, 0.025),
            })
    
    def update(self):
        import random
        self.timer += 1
        if self.timer % 4 == 0 and len(self.particles) < 70:
            self.spawn(1)
        for p in self.particles[:]:
            p["x"] += p["vx"] + math.sin(p["wobble"]) * 0.5
            p["y"] += p["vy"]
            p["wobble"] += p["wobble_speed"]
            p["rotation"] += p["rot_speed"]
            if p["y"] > HEIGHT + 30:
                self.particles.remove(p)
    
    def render(self, surface):
        for p in self.particles:
            x, y = int(p["x"]), int(p["y"])
            s = p["size"]
            c = (255, 200, 220)
            # 十字花瓣形状
            pygame.draw.ellipse(surface, c, (x-s, y-s//2, s*2, s))
            pygame.draw.ellipse(surface, c, (x-s//2, y-s, s, s*2))

# ============ 字体（跨平台兼容） ============
def _load_font(size, bold=False):
    """跨平台字体加载"""
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",      # Windows
        "/System/Library/Fonts/PingFang.ttc",  # macOS
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",  # Linux
        "/system/fonts/DroidSansFallback.ttf",  # Android
    ]
    for path in font_paths:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    # 回退到系统默认字体
    return pygame.font.Font(None, size)

FONT_DIALOGUE = _load_font(24)
FONT_NAME = _load_font(18)
FONT_TITLE = _load_font(36)
FONT_SMALL = _load_font(16)
FONT_CHOICE = _load_font(20)


# ============ 像素渲染工具 ============
class PixelDrawer:
    """像素画风渲染器"""
    PIXEL_SIZE = 3
    
    @classmethod
    def draw_pixel_rect(cls, surface, color, rect, pixel_size=None):
        ps = pixel_size or cls.PIXEL_SIZE
        x, y, w, h = rect
        for px in range(x, x + w, ps):
            for py in range(y, y + h, ps):
                pw = min(ps, x + w - px)
                ph = min(ps, y + h - py)
                pygame.draw.rect(surface, color, (px, py, pw, ph))
    
    @classmethod
    def draw_pixel_outline(cls, surface, color, rect, pixel_size=None):
        ps = pixel_size or cls.PIXEL_SIZE
        x, y, w, h = rect
        for px in range(x, x + w, ps):
            for py in range(y, y + h, ps):
                if (px == x or px + ps >= x + w or py == y or py + ps >= y + h):
                    pw = min(ps, x + w - px)
                    ph = min(ps, y + h - py)
                    pygame.draw.rect(surface, color, (px, py, pw, ph))
    
    @classmethod
    def draw_pixel_line(cls, surface, color, start, end, thickness=3):
        ps = thickness
        x1, y1 = start
        x2, y2 = end
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        steps = max(dx, dy) // ps
        for i in range(steps):
            t = i / steps
            px = int(x1 + (x2 - x1) * t)
            py = int(y1 + (y2 - y1) * t)
            pygame.draw.rect(surface, color, (px, py, ps, ps))
    
    @classmethod
    def pixel_text(cls, surface, text, font, color, x, y, center=False):
        """渲染文字并添加像素描边效果"""
        text_surf = font.render(text, True, color)
        if center:
            text_rect = text_surf.get_rect(center=(x, y))
        else:
            text_rect = text_surf.get_rect(topleft=(x, y))
        surface.blit(text_surf, text_rect)
        return text_rect


# ============ 数据定义 ============
class CharacterState(Enum):
    NEUTRAL = "neutral"
    HAPPY = "happy"
    BLUSH = "blush"
    SAD = "sad"
    ANGRY = "angry"
    SHY = "shy"
    SHOCK = "shock"


@dataclass
class Character:
    name: str
    hair_color: Tuple[int, int, int]
    eye_color: Tuple[int, int, int]
    outfit_color: Tuple[int, int, int]
    skin_color: Tuple[int, int, int] = SKIN
    accessory: str = ""
    personality_desc: str = ""
    affection: int = 0
    
    def get_affection_level(self) -> str:
        if self.affection >= 60: return "❤❤❤"
        elif self.affection >= 30: return "❤❤"
        elif self.affection >= 10: return "❤"
        else: return ""


@dataclass
class Dialogue:
    speaker: str
    text: str
    character_state: CharacterState = CharacterState.NEUTRAL
    expression: str = ""
    background: str = "classroom"


@dataclass
class Choice:
    text: str
    next_label: str
    affection_changes: Dict[str, int] = field(default_factory=dict)
    condition: Optional[str] = None


@dataclass
class Scene:
    label: str
    dialogues: List[Dialogue] = field(default_factory=list)
    choices: List[Choice] = field(default_factory=list)
    on_enter: Optional[str] = None
    background: str = "classroom"
    music: str = ""
    auto_next: Optional[str] = None
    condition: Optional[str] = None


# ============ 角色定义 ============
CHARACTERS = {
    "player": Character("林晓", HAIR_BLACK, BLUE, (50, 60, 80), SKIN, personality_desc="普通高中二年级学生"),
    "yuxuan": Character("林雨萱", HAIR_BROWN, GREEN, (255, 200, 200), SKIN, personality_desc="青梅竹马，温柔体贴的同班同学"),
    "sujin": Character("苏瑾", HAIR_SILVER, PURPLE, (220, 220, 240), (255, 230, 215), personality_desc="学生会会长，高冷傲娇的优等生"),
    "qianxun": Character("沈千寻", HAIR_RED, ORANGE, (255, 220, 180), (255, 240, 225), personality_desc="神秘转校生，活泼开朗的谜之少女"),
}

CHARACTERS["yuxuan"].affection = 10  # 青梅竹马初始好感
CHARACTERS["sujin"].affection = 0
CHARACTERS["qianxun"].affection = 5   # 转校生初始有好奇


# ============ 场景管理器 ============
class SceneManager:
    def __init__(self):
        self.scenes: Dict[str, Scene] = {}
        self.current_scene: Optional[Scene] = None
        self.current_dialogue_index: int = 0
        self.showing_choices: bool = False
        self.choices: List[Choice] = []
        self.selected_choice: int = 0
        self.text_progress: float = 0
        self.text_speed: int = 2
        self.is_text_animating: bool = False
        self.flags: Dict[str, bool] = {}
        self.build_scenes()
    
    def build_scenes(self):
        """构建所有剧情场景"""
        # ========== 序章：樱色学园 ==========
        self.scenes["start"] = Scene(
            label="start",
            background="school_gate",
            dialogues=[
                Dialogue("", "四月的微风拂过脸庞，带着樱花的淡淡香气。"),
                Dialogue("", "我——林晓，终于迎来了高二的开学日。"),
                Dialogue("", "樱色学园，这座城市里最普通却也最特别的一所高中。"),
                Dialogue("", "说它普通，是因为和其他学校一样有教室、操场、食堂……"),
                Dialogue("", "说它特别，是因为——这里承载了我太多的回忆。"),
                Dialogue("", "以及……某种说不清的期待。"),
            ],
            auto_next="morning_classroom",
        )
        
        self.scenes["morning_classroom"] = Scene(
            label="morning_classroom",
            background="classroom",
            dialogues=[
                Dialogue("", "走进熟悉的二年A班教室，已经有不少同学到了。"),
                Dialogue("林雨萱", "晓君，这边这边！我给你占了位置！", CharacterState.HAPPY),
                Dialogue("", "林雨萱从窗边的座位朝我挥手，阳光洒在她的侧脸上。"),
                Dialogue("", "我们是邻居，从小一起长大。从幼儿园开始，她就一直在我身边。"),
                Dialogue("", "有时候我会想，如果没有雨萱，我的生活大概会少了很多色彩吧。"),
                Dialogue("林晓", "来了来了，你怎么每次都来这么早。"),
                Dialogue("林雨萱", "因为……我喜欢清晨的教室嘛！", CharacterState.BLUSH),
                Dialogue("", "雨萱的脸微微泛红，不知道是不是因为阳光的关系。"),
            ],
            auto_next="meet_sujin",
        )
        
        self.scenes["meet_sujin"] = Scene(
            label="meet_sujin",
            background="classroom",
            dialogues=[
                Dialogue("", "就在我坐下准备拿出课本的时候，教室门口出现了一个身影。"),
                Dialogue("苏瑾", "各位同学，请安静一下。"),
                Dialogue("", "银白色的长发，端正的姿态，还有那双仿佛能看透一切的紫色眼眸。"),
                Dialogue("", "她是苏瑾，二年A班的班长兼学生会会长。全校成绩第一的优等生。"),
                Dialogue("苏瑾", "今天开始的新学期，希望大家继续保持良好的学风。", CharacterState.NEUTRAL),
                Dialogue("苏瑾", "尤其是某些人——林晓同学，你上学期期末考试数学只考了62分。", CharacterState.ANGRY),
                Dialogue("林晓", "呃……苏会长，你不用当众揭我短吧……"),
                Dialogue("林雨萱", "噗，晓君你又惹苏会长生气了。"),
                Dialogue("苏瑾", "哼。我只是在尽学生会会长的职责。放学后留下来，我给你补课。", CharacterState.NEUTRAL),
                Dialogue("", "虽然苏瑾总是板着一张脸，但我知道她其实很关心同学。"),
            ],
            auto_next="new_transfer",
        )
        
        self.scenes["new_transfer"] = Scene(
            label="new_transfer",
            background="classroom",
            dialogues=[
                Dialogue("", "就在这时，班主任走进了教室，身边还跟着一个没见过的女生。"),
                Dialogue("班主任", "同学们，这学期我们班来了一位转校生，大家欢迎。"),
                Dialogue("", "一头火红色的短发，琥珀色的眼睛带着几分俏皮和神秘。"),
                Dialogue("沈千寻", "大家好，我叫沈千寻！从今天开始就是二年A班的一员啦~", CharacterState.HAPPY),
                Dialogue("沈千寻", "请大家多多关照！啊，那边的空位……"),
                Dialogue("", "还没等班主任安排，千寻就径直走到了我旁边的空位坐下。"),
                Dialogue("沈千寻", "你好，你叫什么名字？你的眼神很有意思呢——", CharacterState.HAPPY),
                Dialogue("沈千寻", "我在你眼里看到了……不一样的东西。", CharacterState.NEUTRAL),
                Dialogue("林晓", "我、我叫林晓……什么叫不一样的东西？"),
                Dialogue("沈千寻", "秘密~以后你就知道了。", CharacterState.HAPPY),
                Dialogue("", "千寻歪着头冲我笑了笑，那笑容里仿佛藏着什么。"),
            ],
            auto_next="school_festival",
        )
        
        # ========== 学园祭 ==========
        self.scenes["school_festival"] = Scene(
            label="school_festival",
            background="amusement_park",
            dialogues=[
                Dialogue("", "开学后不久，樱色学园迎来了每年一度的学园祭。"),
                Dialogue("", "整个校园被装饰得五彩斑斓，到处是摊位和欢声笑语。"),
                Dialogue("", "我们二年A班决定开一个执事咖啡厅——女生们穿女仆装，男生们穿执事服。"),
                Dialogue("林雨萱", "晓君穿执事服好帅！", CharacterState.HAPPY),
                Dialogue("林晓", "你也……那个……女仆装很适合你。", CharacterState.BLUSH),
                Dialogue("林雨萱", "真的吗？嘿嘿~", CharacterState.BLUSH),
                Dialogue("苏瑾", "不要在工作时间闲聊。林晓，三号桌的客人要续杯。", CharacterState.ANGRY),
                Dialogue("林晓", "是是是，苏会长……啊不是，苏领班。"),
                Dialogue("", "苏瑾穿着女仆装指挥全局的样子，意外地很有魄力——不如说太有魄力了。"),
                Dialogue("沈千寻", "我来帮忙啦！哇，大家都在！", CharacterState.HAPPY),
                Dialogue("", "千寻也换上了女仆装，红发配上黑白裙摆，像一团跳动的火焰。"),
                Dialogue("沈千寻", "林晓林晓，有客人说想吃我做的炒面面包！", CharacterState.HAPPY),
                Dialogue("林晓", "这里是咖啡厅不是食堂啊……"),
                Dialogue("", "学园祭的第一天就在这样的热闹中过去了。"),
                Dialogue("", "傍晚，收拾完摊位后，三个女生分别来找我——"),
                Dialogue("林雨萱", "晓君，后夜祭的篝火晚会，要不要一起去看？", CharacterState.SHY),
                Dialogue("苏瑾", "林晓，学生会那边需要你帮忙搬器材。", CharacterState.NEUTRAL),
                Dialogue("沈千寻", "林晓！后山有烟花！我们溜出去看吧！", CharacterState.HAPPY),
                Dialogue("", "学园祭的夜晚，看来注定不会平静了。"),
            ],
            choices=[
                Choice("和雨萱去篝火晚会", "festival_yuxuan", {"yuxuan": 8}),
                Choice("帮苏瑾搬器材", "festival_sujin", {"sujin": 8}),
                Choice("跟千寻去看烟花", "festival_qianxun", {"qianxun": 8}),
            ],
        )
        
        self.scenes["festival_yuxuan"] = Scene(
            label="festival_yuxuan",
            background="park_night",
            dialogues=[
                Dialogue("", "篝火在操场中央熊熊燃烧，火星飞舞在夜空中。"),
                Dialogue("林雨萱", "好漂亮……", CharacterState.HAPPY),
                Dialogue("林晓", "嗯，每年学园祭的篝火都是最让人期待的部分。"),
                Dialogue("林雨萱", "晓君，你知道吗？有个传说……", CharacterState.SHY),
                Dialogue("林雨萱", "在篝火晚会上一起跳舞的两个人，会永远在一起。"),
                Dialogue("", "周围的同学们已经手拉手围着篝火跳起了土风舞。"),
                Dialogue("林晓", "那……要不要试试？"),
                Dialogue("林雨萱", "嗯！", CharacterState.BLUSH),
                Dialogue("", "我牵起雨萱的手，加入了跳舞的人群。"),
                Dialogue("", "火光映在雨萱的脸上，她的笑容比任何时候都要灿烂。"),
                Dialogue("", "那一刻，我隐约明白了——某种感情正在心底悄悄发芽。"),
            ],
            auto_next="first_choice",
        )
        
        self.scenes["festival_sujin"] = Scene(
            label="festival_sujin",
            background="classroom",
            dialogues=[
                Dialogue("", "我跟着苏瑾来到学生会办公室，里面堆满了学园祭用的器材。"),
                Dialogue("苏瑾", "把这些音响设备和灯光器材搬到仓库。", CharacterState.NEUTRAL),
                Dialogue("林晓", "这么多？其他人呢？"),
                Dialogue("苏瑾", "其他人都去篝火晚会了。", CharacterState.SAD),
                Dialogue("", "苏瑾的语气里有一丝难以察觉的落寞。"),
                Dialogue("林晓", "……苏会长不去篝火晚会吗？"),
                Dialogue("苏瑾", "我是学生会会长，学园祭的善后是我的职责。", CharacterState.NEUTRAL),
                Dialogue("苏瑾", "而且……没人邀请我。", CharacterState.SHY),
                Dialogue("", "沉默了一会儿后，我放下手中的器材。"),
                Dialogue("林晓", "那等搬完这些，我陪你去。虽然篝火可能已经结束了。"),
                Dialogue("苏瑾", "……笨蛋。", CharacterState.BLUSH),
                Dialogue("", "苏瑾低下头，但我看到她的嘴角微微上扬。"),
                Dialogue("", "那天晚上我们搬完器材已经快十点了。篝火确实已经熄灭。"),
                Dialogue("", "但苏瑾说了一句让我意外的话——"),
                Dialogue("苏瑾", "明年……如果你还愿意帮忙的话，可以早点来。", CharacterState.SHY),
                Dialogue("", "这是我第一次看到苏瑾露出这样的表情。"),
            ],
            auto_next="first_choice",
        )
        
        self.scenes["festival_qianxun"] = Scene(
            label="festival_qianxun",
            background="clock_tower_sunset",
            dialogues=[
                Dialogue("", "千寻拉着我穿过人群，一路跑到了后山的小山坡上。"),
                Dialogue("沈千寻", "这里是我发现的秘密地点！视野超好的！", CharacterState.HAPPY),
                Dialogue("", "话音刚落，第一束烟花就在夜空中绽放。"),
                Dialogue("", "金色的、红色的、绿色的光芒接连不断地在头顶盛开。"),
                Dialogue("沈千寻", "呐，林晓。", CharacterState.NEUTRAL),
                Dialogue("沈千寻", "你知道吗？烟花虽然短暂，但每一朵都会被人记住。"),
                Dialogue("沈千寻", "我希望我的人生也是这样——短暂也没关系，但要足够灿烂。"),
                Dialogue("林晓", "……你说话怎么突然这么沉重。"),
                Dialogue("沈千寻", "哈哈，开玩笑的啦！", CharacterState.HAPPY),
                Dialogue("", "但千寻的笑容里，似乎藏着什么我不能触及的东西。"),
                Dialogue("", "那天晚上，我们坐在山坡上看完了整场烟花。"),
                Dialogue("沈千寻", "谢谢你陪我。这是我来这所学校后，最开心的一天。", CharacterState.SHY),
                Dialogue("", "月光下，千寻的侧脸有一种说不出的美。"),
            ],
            auto_next="first_choice",
        )
        
        # ========== 第一个选择：放学后 ==========
        self.scenes["first_choice"] = Scene(
            label="first_choice",
            background="classroom_sunset",
            dialogues=[
                Dialogue("", "开学的第一天很快过去了。放学的铃声响起。"),
                Dialogue("", "我收拾书包的时候，注意到三件事同时发生了——"),
                Dialogue("", "雨萱站在门口等着我一起回家。"),
                Dialogue("", "苏瑾拿着数学笔记本朝我走来，看来补课是逃不掉了。"),
                Dialogue("", "千寻在教室后面朝我招手，似乎想约我一起去哪里。"),
                Dialogue("", "我该怎么做呢……"),
            ],
            choices=[
                Choice("和雨萱一起回家", "route_yuxuan", {"yuxuan": 10}),
                Choice("接受苏瑾的补课", "route_sujin", {"sujin": 10}),
                Choice("去看看千寻想做什么", "route_qianxun", {"qianxun": 10}),
            ],
        )
        
        # ========== 林雨萱路线 ==========
        self.scenes["route_yuxuan"] = Scene(
            label="route_yuxuan",
            background="street_sunset",
            dialogues=[
                Dialogue("", "我对苏瑾说了句「明天一定补课」，又朝千寻抱歉地笑了笑。"),
                Dialogue("", "然后快步走向等在门口的雨萱。"),
                Dialogue("林雨萱", "我还以为你会去补课呢。", CharacterState.HAPPY),
                Dialogue("林晓", "数学什么时候都能补，但和雨萱一起回家的路，少走一次就少一次。"),
                Dialogue("林雨萱", "笨、笨蛋……说什么呢……", CharacterState.BLUSH),
                Dialogue("", "夕阳把我们的影子拉得很长，我注意到雨萱走路的步伐比平时慢了半拍。"),
                Dialogue("", "她在故意拖延回家的时间。"),
            ],
            auto_next="yuxuan_park",
        )
        
        self.scenes["yuxuan_park"] = Scene(
            label="yuxuan_park",
            background="park",
            dialogues=[
                Dialogue("", "路过家附近的公园时，雨萱突然停下了脚步。"),
                Dialogue("林雨萱", "晓君，你还记得吗？我们小时候经常在这个公园玩。"),
                Dialogue("林晓", "当然记得。你那时候胆子小，爬滑梯都要我陪着。"),
                Dialogue("林雨萱", "现在也是啊……", CharacterState.SHY),
                Dialogue("林雨萱", "有时候我觉得，如果没有晓君在身边，很多事情我都不敢去尝试。"),
                Dialogue("", "晚风吹起雨萱的长发，她低着头，手指不自觉地绞在一起。"),
                Dialogue("林雨萱", "新学期开始了，我在想……我们的关系是不是也该……", CharacterState.BLUSH),
                Dialogue("", "雨萱的声音越来越小，但她的意思已经再明显不过了。"),
            ],
            choices=[
                Choice("「我也想和你……更进一步。」", "yuxuan_confess", {"yuxuan": 20}),
                Choice("「我们是永远的好朋友。」", "yuxuan_friend", {"yuxuan": 5}),
                Choice("「时间不早了，先回家吧。」", "yuxuan_avoid", {}),
            ],
        )
        
        self.scenes["yuxuan_confess"] = Scene(
            label="yuxuan_confess",
            background="park_night",
            dialogues=[
                Dialogue("", "我深吸一口气，握住了雨萱的手。"),
                Dialogue("林晓", "雨萱，其实我也一直在想这件事。"),
                Dialogue("林晓", "从小时候到现在，你一直是我最重要的人。"),
                Dialogue("林雨萱", "晓君……", CharacterState.BLUSH),
                Dialogue("林晓", "所以，如果要说更进一步的话——我也希望如此。"),
                Dialogue("", "雨萱的眼泪滑落下来，但嘴角却是笑着的。"),
                Dialogue("林雨萱", "太好了……我还以为你会觉得我很奇怪。"),
                Dialogue("林雨萱", "毕竟我们从小一起长大，突然说这些……", CharacterState.SHY),
                Dialogue("林晓", "正因如此，我才更确定自己的心意。"),
                Dialogue("", "那天晚上，我们在公园里坐了很久。"),
                Dialogue("", "星星一颗颗亮起来，仿佛在为我们的心意作见证。"),
            ],
            auto_next="yuxuan_date",
        )
        
        self.scenes["yuxuan_date"] = Scene(
            label="yuxuan_date",
            background="street_day",
            dialogues=[
                Dialogue("", "之后的日子里，我和雨萱的关系变得比以前更亲密了。"),
                Dialogue("", "周末，我们约好一起去逛街——这是我们的第一次正式约会。"),
                Dialogue("林雨萱", "晓君！这边这边，这家店的蛋糕超好吃的！", CharacterState.HAPPY),
                Dialogue("林晓", "你怎么知道？"),
                Dialogue("林雨萱", "嘿嘿，我提前做了功课嘛……你看，我列了一个清单。", CharacterState.HAPPY),
                Dialogue("", "雨萱拿出一张写满了字的便签，上面密密麻麻记着各种店铺和甜品。"),
                Dialogue("林晓", "你这是准备了多久啊……"),
                Dialogue("林雨萱", "从我们……那个之后，就开始准备了。", CharacterState.BLUSH),
                Dialogue("", "看着雨萱认真的样子，我的心里涌起一股暖流。"),
                Dialogue("林晓", "那今天就按照你的清单，一家一家逛吧。"),
            ],
            auto_next="yuxuan_cooking",
        )
        
        self.scenes["yuxuan_cooking"] = Scene(
            label="yuxuan_cooking",
            background="classroom",
            dialogues=[
                Dialogue("", "约会后的下一个周末，雨萱邀请我去她家。"),
                Dialogue("林雨萱", "今天我爸妈都不在家！我、我想给你做饭吃……", CharacterState.SHY),
                Dialogue("林晓", "你会做饭？我怎么不知道。"),
                Dialogue("林雨萱", "最近在偷偷学的嘛……想给你一个惊喜。", CharacterState.BLUSH),
                Dialogue("", "雨萱的家就在我家隔壁，走路只要三十秒。"),
                Dialogue("", "厨房里传来锅碗瓢盆的声音，还有雨萱的惊呼声。"),
                Dialogue("林雨萱", "啊！盐放多了！不对不对，这是糖……", CharacterState.SAD),
                Dialogue("林晓", "需要帮忙吗？"),
                Dialogue("林雨萱", "不要！你坐着等就好！", CharacterState.ANGRY),
                Dialogue("", "最终端上桌的是一盘看起来有些惨不忍睹的蛋包饭。"),
                Dialogue("", "蛋皮破了，番茄酱画的心形歪歪扭扭。"),
                Dialogue("林雨萱", "对不起……和想象中的完全不一样……", CharacterState.SAD),
                Dialogue("林晓", "（尝了一口）很好吃啊。"),
                Dialogue("林雨萱", "真的吗？！", CharacterState.HAPPY),
                Dialogue("林晓", "真的。因为是你做的。"),
                Dialogue("林雨萱", "……笨蛋。这种话以后要多说。", CharacterState.BLUSH),
                Dialogue("", "阳光透过窗帘洒在餐桌上，我看着雨萱笨拙却认真的模样。"),
                Dialogue("", "这样的日常，如果可以一直持续下去就好了。"),
            ],
            auto_next="yuxuan_kiss",
        )
        
        self.scenes["yuxuan_kiss"] = Scene(
            label="yuxuan_kiss",
            background="rooftop_sunset",
            dialogues=[
                Dialogue("", "傍晚，我们来到了学校的天台——这是我们小时候的秘密基地。"),
                Dialogue("林雨萱", "好怀念啊，以前我们经常在这里看夕阳。"),
                Dialogue("林晓", "嗯，每次你考砸了就会躲在这里哭。"),
                Dialogue("林雨萱", "不要说黑历史啦！", CharacterState.ANGRY),
                Dialogue("林晓", "但每次都是我在这里找到你，然后……陪你到天黑。"),
                Dialogue("", "雨萱沉默了一会儿，然后转过身面对我。"),
                Dialogue("林雨萱", "晓君，谢谢你。谢谢你一直在我身边。", CharacterState.BLUSH),
                Dialogue("林雨萱", "以后……也请一直这样陪着我，好不好？"),
                Dialogue("", "夕阳的余晖洒在雨萱的脸上，她的眼睛比任何时候都要明亮。"),
                Dialogue("林晓", "……好。我答应你。"),
                Dialogue("", "我轻轻抱住雨萱，在她额头上落下一个吻。"),
                Dialogue("", "这一刻，整个世界仿佛都安静了下来。"),
            ],
            auto_next="ending_yuxuan_good",
        )
        
        self.scenes["yuxuan_friend"] = Scene(
            label="yuxuan_friend",
            background="park_night",
            dialogues=[
                Dialogue("林晓", "雨萱，你是我最重要的朋友。永远都是。"),
                Dialogue("", "雨萱愣了一下，然后露出了一个有些勉强的微笑。"),
                Dialogue("林雨萱", "嗯……朋友啊。也是呢。", CharacterState.SAD),
                Dialogue("", "我是不是说错了什么？雨萱的表情让我有些不安。"),
                Dialogue("林雨萱", "没关系，晓君。我们回家吧。"),
                Dialogue("", "一路上，雨萱没有再说话。气氛有些微妙。"),
            ],
            auto_next="yuxuan_normal_path",
        )
        
        self.scenes["yuxuan_normal_path"] = Scene(
            label="yuxuan_normal_path",
            background="classroom",
            dialogues=[
                Dialogue("", "之后的日子里，雨萱对我的态度变得有些若即若离。"),
                Dialogue("", "她还是会像往常一样给我占座位、带便当，但眼神里多了一丝距离感。"),
                Dialogue("", "某天放学后，我在桌上发现了一封信。"),
                Dialogue("", "「晓君，谢谢你一直以来的照顾。但我想我们需要一点距离。」"),
                Dialogue("", "「不是因为讨厌你，恰恰相反——是因为太喜欢了。」"),
                Dialogue("", "「所以，请给我一些时间。」"),
                Dialogue("", "看着熟悉的字迹，我陷入了沉思。"),
            ],
            auto_next="ending_yuxuan_normal",
        )
        
        self.scenes["yuxuan_avoid"] = Scene(
            label="yuxuan_avoid",
            background="park_night",
            dialogues=[
                Dialogue("林晓", "时间不早了，我们先回家吧。明天还要上课。"),
                Dialogue("", "雨萱抬起头看着我，眼中闪过一丝失落。"),
                Dialogue("林雨萱", "……也是呢。走吧。", CharacterState.SAD),
                Dialogue("", "我假装没有注意到她的情绪变化，转身朝家的方向走去。"),
                Dialogue("", "背后传来雨萱轻轻的叹息。我加快了脚步。"),
            ],
            auto_next="yuxuan_drift",
        )
        
        self.scenes["yuxuan_drift"] = Scene(
            label="yuxuan_drift",
            background="classroom",
            dialogues=[
                Dialogue("", "那天之后，雨萱不再像以前那样粘着我了。"),
                Dialogue("", "她开始和班上其他同学走得更近，偶尔在走廊遇到也只是轻轻点头。"),
                Dialogue("", "有一天我鼓起勇气想和她说话，她却笑着说——"),
                Dialogue("林雨萱", "晓君，不用担心我。我也该学会自己走路了。", CharacterState.NEUTRAL),
                Dialogue("", "她的笑容很温柔，但也很遥远。"),
                Dialogue("", "我们之间那些只属于青梅竹马的默契，正在一点点消散。"),
            ],
            auto_next="ending_yuxuan_bad",
        )
        
        # ========== 苏瑾路线 ==========
        self.scenes["route_sujin"] = Scene(
            label="route_sujin",
            background="classroom_sunset",
            dialogues=[
                Dialogue("", "我对雨萱和千寻说了声抱歉，然后坐回了座位。"),
                Dialogue("苏瑾", "哼，算你还有点觉悟。", CharacterState.NEUTRAL),
                Dialogue("林晓", "苏会长亲自补课，我哪敢不给面子。"),
                Dialogue("苏瑾", "少贫嘴。翻开数学课本第42页，我们从二次函数开始。"),
                Dialogue("", "苏瑾的讲解非常清晰，每一个公式的推导都毫不含糊。"),
                Dialogue("", "不知不觉间，教室里只剩下我们两个人。夕阳把黑板染成了金色。"),
                Dialogue("苏瑾", "……你其实不笨，只是不够认真。", CharacterState.NEUTRAL),
                Dialogue("林晓", "这是夸奖我吗？"),
                Dialogue("苏瑾", "你觉得呢？", CharacterState.SHY),
            ],
            auto_next="sujin_library",
        )
        
        self.scenes["sujin_library"] = Scene(
            label="sujin_library",
            background="library",
            dialogues=[
                Dialogue("", "第二天的午休时间，我在图书馆遇到了苏瑾。"),
                Dialogue("", "她一个人坐在靠窗的位置，面前堆着一摞学生会文件。"),
                Dialogue("林晓", "苏会长，午饭吃了吗？"),
                Dialogue("苏瑾", "……还没。这些文件必须在今天处理完。", CharacterState.SAD),
                Dialogue("林晓", "那我帮你吧。虽然我数学不行，但整理文件应该没问题。"),
                Dialogue("苏瑾", "你？", CharacterState.NEUTRAL),
                Dialogue("", "苏瑾将信将疑地看着我，但还是分了一叠文件给我。"),
                Dialogue("", "我们就这样安静地工作了一个中午。偶尔抬头，能看到她专注的侧脸。"),
                Dialogue("苏瑾", "……谢谢。", CharacterState.SHY),
                Dialogue("", "她的声音很轻，但这句话似乎花了她很大的勇气。"),
            ],
            auto_next="sujin_rain",
        )
        
        self.scenes["sujin_rain"] = Scene(
            label="sujin_rain",
            background="school_gate_rain",
            dialogues=[
                Dialogue("", "放学时突然下起了大雨。我没带伞，在校门口发愁。"),
                Dialogue("苏瑾", "你没带伞？", CharacterState.NEUTRAL),
                Dialogue("林晓", "忘记看天气预报了……"),
                Dialogue("苏瑾", "……真拿你没办法。进来吧。", CharacterState.SHY),
                Dialogue("", "苏瑾撑开一把深蓝色的伞，示意我站到她旁边。"),
                Dialogue("", "雨滴敲打在伞面上，发出清脆的声音。"),
                Dialogue("", "我们之间的距离很近，能闻到她发间淡淡的香味。"),
                Dialogue("林晓", "苏会长，你身上好好闻。"),
                Dialogue("苏瑾", "笨、笨蛋！不要说这种奇怪的话！", CharacterState.BLUSH),
            ],
            choices=[
                Choice("「苏瑾，我有话想对你说。」", "sujin_confess", {"sujin": 20}),
                Choice("「谢谢你送我，明天见。」", "sujin_thanks", {"sujin": 5}),
                Choice("默默走路不说话", "sujin_silent", {}),
            ],
        )
        
        self.scenes["sujin_confess"] = Scene(
            label="sujin_confess",
            background="street_rain",
            dialogues=[
                Dialogue("林晓", "苏瑾，我有话想对你说。"),
                Dialogue("苏瑾", "……什么？", CharacterState.NEUTRAL),
                Dialogue("林晓", "这段时间和你相处，我发现你不像表面看起来那么冷酷。"),
                Dialogue("林晓", "你关心同学，做事认真，偶尔还会害羞……我觉得这样的你，很可爱。"),
                Dialogue("苏瑾", "可、可爱？！你在胡说什么！", CharacterState.BLUSH),
                Dialogue("林晓", "我是认真的。苏瑾，我喜欢你。"),
                Dialogue("", "苏瑾停下了脚步，雨伞微微倾斜。雨滴落在她的肩上，但她浑然不觉。"),
                Dialogue("苏瑾", "……你知道你在说什么吗？", CharacterState.SHY),
                Dialogue("苏瑾", "我可是学生会会长，而你是一个连二次函数都搞不清楚的笨蛋。"),
                Dialogue("林晓", "我知道。但喜欢一个人，和数学成绩没有关系吧？"),
                Dialogue("", "苏瑾沉默了很久。然后她做了一个我意想不到的动作——"),
                Dialogue("", "她把伞柄塞到我手里，然后转身跑进了雨里。"),
                Dialogue("苏瑾", "笨蛋！明天放学后，图书馆见！", CharacterState.BLUSH),
                Dialogue("", "她的背影消失在雨幕中，但她的声音里带着笑意。"),
            ],
            auto_next="sujin_study_date",
        )
        
        self.scenes["sujin_study_date"] = Scene(
            label="sujin_study_date",
            background="library",
            dialogues=[
                Dialogue("", "从那以后，图书馆成了我们独处的秘密基地。"),
                Dialogue("", "说是补课，但苏瑾的教学方式越来越温柔，偶尔还会带点心给我。"),
                Dialogue("苏瑾", "这是我自己做的曲奇。不好吃的话不许说出来。", CharacterState.SHY),
                Dialogue("林晓", "苏会长还会做点心？这可真是大新闻。"),
                Dialogue("苏瑾", "如果敢说出去你就死定了。", CharacterState.ANGRY),
                Dialogue("", "我尝了一口——出乎意料地好吃。"),
                Dialogue("林晓", "这太好吃了！"),
                Dialogue("苏瑾", "……是吗。那就好。", CharacterState.HAPPY),
                Dialogue("", "苏瑾露出了难得的笑容，那一刻我确信了自己的选择。"),
            ],
            auto_next="sujin_rooftop",
        )
        
        self.scenes["sujin_rooftop"] = Scene(
            label="sujin_rooftop",
            background="rooftop_sunset",
            dialogues=[
                Dialogue("", "某个放学的傍晚，苏瑾约我去了天台。"),
                Dialogue("", "天台上只有我们两个人，远处是城市的天际线。"),
                Dialogue("苏瑾", "林晓，我有件事想告诉你。", CharacterState.NEUTRAL),
                Dialogue("林晓", "什么事？"),
                Dialogue("苏瑾", "我父母希望我高三去国外留学。", CharacterState.SAD),
                Dialogue("", "风吹起苏瑾的银发，她的表情比平时更加难以捉摸。"),
                Dialogue("苏瑾", "但我……还在犹豫。", CharacterState.SHY),
                Dialogue("林晓", "是因为学生会的工作吗？"),
                Dialogue("苏瑾", "不是。", CharacterState.SHY),
                Dialogue("苏瑾", "是因为……这里有我不想离开的人。", CharacterState.BLUSH),
                Dialogue("", "苏瑾说这句话的时候，没有看我的眼睛。"),
                Dialogue("", "但我知道她说的是谁。"),
                Dialogue("林晓", "那就不走。"),
                Dialogue("苏瑾", "……就这么简单？", CharacterState.SHOCK),
                Dialogue("林晓", "就这么简单。因为那个人，也不想你走。"),
                Dialogue("", "苏瑾沉默了很久，然后轻轻靠在了我的肩上。"),
                Dialogue("苏瑾", "……你知道吗？你是第一个让我觉得不用逞强的人。"),
                Dialogue("苏瑾", "在你面前，我可以不是完美的学生会会长。"),
                Dialogue("苏瑾", "我也可以只是一个……普通的女生。", CharacterState.SHY),
                Dialogue("", "夕阳把我们的影子融在一起，仿佛永远不会分开。"),
            ],
            auto_next="ending_sujin_good",
        )
        
        self.scenes["sujin_thanks"] = Scene(
            label="sujin_thanks",
            background="street_rain",
            dialogues=[
                Dialogue("林晓", "苏会长，谢谢你送我。明天见。"),
                Dialogue("苏瑾", "……嗯。明天记得看天气预报。", CharacterState.NEUTRAL),
                Dialogue("", "苏瑾微微点头，转身走进了公寓楼。"),
                Dialogue("", "我在雨里站了一会儿，心里有些说不清的感觉。"),
            ],
            auto_next="sujin_normal_path",
        )
        
        self.scenes["sujin_normal_path"] = Scene(
            label="sujin_normal_path",
            background="classroom",
            dialogues=[
                Dialogue("", "日子一天天过去，我和苏瑾之间始终保持着一种微妙的距离。"),
                Dialogue("", "她会继续给我补课，但话越来越少。"),
                Dialogue("", "某天，她在补课后突然说——"),
                Dialogue("苏瑾", "林晓，下学期的学生会竞选，我会推荐一个新的学习委员。", CharacterState.NEUTRAL),
                Dialogue("苏瑾", "因为……我可能会转去理科实验班。"),
                Dialogue("林晓", "什么？"),
                Dialogue("苏瑾", "这是我的决定。和任何人都没有关系。", CharacterState.SAD),
                Dialogue("", "那张总是冷冰冰的脸，第一次露出了脆弱的裂痕。"),
            ],
            auto_next="ending_sujin_normal",
        )
        
        self.scenes["sujin_silent"] = Scene(
            label="sujin_silent",
            background="street_rain",
            dialogues=[
                Dialogue("", "我们沉默地走完了剩下的路。"),
                Dialogue("", "苏瑾的表情像往常一样冷淡，但我隐约感觉到一丝失望。"),
                Dialogue("苏瑾", "到了。", CharacterState.NEUTRAL),
                Dialogue("林晓", "嗯……谢谢你。"),
                Dialogue("苏瑾", "不客气。作为学生会会长，这是理所当然的。", CharacterState.NEUTRAL),
                Dialogue("", "她特意强调了「学生会会长」这几个字。"),
                Dialogue("", "然后转身离开，没有回头。"),
            ],
            auto_next="ending_sujin_bad",
        )
        
        # ========== 沈千寻路线 ==========
        self.scenes["route_qianxun"] = Scene(
            label="route_qianxun",
            background="classroom_sunset",
            dialogues=[
                Dialogue("", "我对雨萱说了句「今天你自己先回去」，又朝苏瑾摆了摆手。"),
                Dialogue("", "然后走向教室后面的千寻。"),
                Dialogue("沈千寻", "哦？你选我了？", CharacterState.HAPPY),
                Dialogue("林晓", "什么选你了……我只是好奇你想做什么。"),
                Dialogue("沈千寻", "嘿嘿，跟我来就知道了！", CharacterState.HAPPY),
                Dialogue("", "千寻拉着我的手腕跑出了教室，完全不顾周围同学的目光。"),
            ],
            auto_next="qianxun_tower",
        )
        
        self.scenes["qianxun_tower"] = Scene(
            label="qianxun_tower",
            background="clock_tower",
            dialogues=[
                Dialogue("", "千寻带我来到了学校后方的一座老钟楼。"),
                Dialogue("林晓", "这里不是禁止进入的吗？"),
                Dialogue("沈千寻", "规则就是用来打破的嘛~而且我有钥匙哦。", CharacterState.HAPPY),
                Dialogue("林晓", "你怎么会有钥匙？！"),
                Dialogue("沈千寻", "秘密~不过我可以告诉你一件事。", CharacterState.NEUTRAL),
                Dialogue("", "千寻的表情突然变得认真起来。"),
                Dialogue("沈千寻", "我转来这所学校，是有原因的。"),
                Dialogue("沈千寻", "我在找一个人。一个在我小时候救过我的人。"),
                Dialogue("沈千寻", "我只记得，那个人在这所学校，手上有一道月牙形的疤痕。"),
                Dialogue("", "我下意识地看了一眼自己的左手——手腕处那道小小的月牙疤。"),
                Dialogue("林晓", "……", CharacterState.NEUTRAL),
            ],
            auto_next="qianxun_scar",
        )
        
        self.scenes["qianxun_scar"] = Scene(
            label="qianxun_scar",
            background="clock_tower",
            dialogues=[
                Dialogue("沈千寻", "你怎么了？", CharacterState.NEUTRAL),
                Dialogue("林晓", "没、没什么。你说的那个人，有什么特征？"),
                Dialogue("沈千寻", "唔……大概十年前，在城东的河边，我不小心掉进了水里。"),
                Dialogue("沈千寻", "是一个男孩跳下来救了我。他只留下了手上的疤痕。"),
                Dialogue("", "十年前……城东的河边……月牙形的疤痕……"),
                Dialogue("", "记忆的碎片在脑海中拼凑。那个夏天，那个在水中挣扎的小女孩——"),
                Dialogue("", "难道就是千寻？"),
            ],
            choices=[
                Choice("「那个人就是我。」（伸出左手）", "qianxun_reveal", {"qianxun": 25}),
                Choice("「也许那个人已经不在这所学校了。」", "qianxun_hide", {}),
                Choice("保持沉默", "qianxun_silent_choice", {"qianxun": -5}),
            ],
        )
        
        self.scenes["qianxun_reveal"] = Scene(
            label="qianxun_reveal",
            background="clock_tower_sunset",
            dialogues=[
                Dialogue("", "我慢慢伸出了左手，挽起袖子，露出了那道月牙形的疤痕。"),
                Dialogue("林晓", "十年前，城东河边，一个穿粉色连衣裙的小女孩。"),
                Dialogue("林晓", "她掉进了水里，我把她拉了上来，但手臂被石头划伤了。"),
                Dialogue("沈千寻", "……", CharacterState.SHOCK),
                Dialogue("", "千寻的眼中涌出了泪水。她的手颤抖着触碰我手腕上的疤痕。"),
                Dialogue("沈千寻", "真的是你……我找你找了好久好久……", CharacterState.BLUSH),
                Dialogue("沈千寻", "你知道我转了多少次学吗？这是第八所学校了……", CharacterState.SAD),
                Dialogue("林晓", "八所……你一直在找我？"),
                Dialogue("沈千寻", "因为！因为你救了我的命！而且……", CharacterState.BLUSH),
                Dialogue("沈千寻", "从那天起，我就一直一直，没有忘记过你。"),
                Dialogue("", "千寻扑进我的怀里，哭得像十年前那个小女孩。"),
                Dialogue("", "我轻轻拍着她的背，感觉命运真的很奇妙。"),
            ],
            auto_next="qianxun_date",
        )
        
        self.scenes["qianxun_date"] = Scene(
            label="qianxun_date",
            background="amusement_park",
            dialogues=[
                Dialogue("", "周末，千寻硬拉着我去了游乐园。"),
                Dialogue("沈千寻", "来嘛来嘛！我从来没去过游乐园！", CharacterState.HAPPY),
                Dialogue("林晓", "八所学校，一个游乐园都没去过？"),
                Dialogue("沈千寻", "因为我要找人啊！哪有时间玩。", CharacterState.NEUTRAL),
                Dialogue("", "千寻像个孩子一样在各个项目之间跑来跑去。"),
                Dialogue("", "摩天轮上，她靠在我的肩上，轻声说——"),
                Dialogue("沈千寻", "林晓，找到你是我这辈子最幸运的事。", CharacterState.SHY),
                Dialogue("沈千寻", "所以从现在开始，我会紧紧抓住你，不会再让你跑掉了。"),
                Dialogue("", "摩天轮缓缓升到最高点，整个城市的灯火在我们脚下闪烁。"),
            ],
            auto_next="qianxun_stargazing",
        )
        
        self.scenes["qianxun_stargazing"] = Scene(
            label="qianxun_stargazing",
            background="park_night",
            dialogues=[
                Dialogue("", "从游乐园出来已经是晚上，千寻又拉着我去了附近的山丘。"),
                Dialogue("沈千寻", "你看你看，今天的星星特别多！", CharacterState.HAPPY),
                Dialogue("", "她躺倒在草地上，手指着天空。"),
                Dialogue("林晓", "你好像什么都很喜欢——烟花、摩天轮、星星……"),
                Dialogue("沈千寻", "因为这些都是我和你的回忆啊。", CharacterState.SHY),
                Dialogue("沈千寻", "你知道吗？在我转学的前一天晚上，我对着星星许了一个愿。"),
                Dialogue("沈千寻", "我许的愿望是——在新的学校，找到那个让我心动的人。"),
                Dialogue("沈千寻", "然后第二天，我就遇到了你。", CharacterState.HAPPY),
                Dialogue("林晓", "……这也太巧了。"),
                Dialogue("沈千寻", "不是巧合，是命运！", CharacterState.HAPPY),
                Dialogue("", "千寻翻了个身，双手撑着脸颊看着我。"),
                Dialogue("沈千寻", "林晓，虽然我不像雨萱那样温柔，也不像苏瑾那样可靠……"),
                Dialogue("沈千寻", "但我保证，我会用我的方式让你幸福。", CharacterState.BLUSH),
                Dialogue("沈千寻", "就像星星一样——虽然很小，但会一直为你发光。"),
                Dialogue("", "月光洒在千寻的脸上，她的眼睛比天上的星星还要亮。"),
                Dialogue("", "我伸手揉了揉她的头发。"),
                Dialogue("林晓", "你不需要像任何人。你是沈千寻，这就够了。"),
                Dialogue("沈千寻", "……这种时候，你应该亲我才对吧？", CharacterState.SHY),
                Dialogue("", "随后的一切，都融化在了星光之中。"),
            ],
            auto_next="ending_qianxun_good",
        )
        
        self.scenes["qianxun_hide"] = Scene(
            label="qianxun_hide",
            background="clock_tower",
            dialogues=[
                Dialogue("林晓", "已经十年了，也许那个人已经不在这所学校了。"),
                Dialogue("沈千寻", "……也许吧。", CharacterState.SAD),
                Dialogue("", "千寻的眼神黯淡了一下，但很快又恢复了笑容。"),
                Dialogue("沈千寻", "不过没关系！我不会放弃的！", CharacterState.HAPPY),
                Dialogue("", "那一刻我心里有些愧疚，但我不知道自己为什么不敢说出口。"),
            ],
            auto_next="qianxun_normal_path",
        )
        
        self.scenes["qianxun_normal_path"] = Scene(
            label="qianxun_normal_path",
            background="classroom",
            dialogues=[
                Dialogue("", "之后的日子里，千寻依然像往常一样开朗。"),
                Dialogue("", "但我注意到她有时会独自望着窗外发呆。"),
                Dialogue("", "某天午休，她突然对我说——"),
                Dialogue("沈千寻", "林晓，如果有一天我找到了那个人……你觉得他会记得我吗？", CharacterState.SAD),
                Dialogue("林晓", "……一定会记得的。"),
                Dialogue("沈千寻", "是吗。那就好。", CharacterState.NEUTRAL),
                Dialogue("", "千寻笑了笑，但那笑容里带着一丝释然。"),
                Dialogue("", "我不知道她是否已经察觉到了什么。"),
            ],
            auto_next="ending_qianxun_normal",
        )
        
        self.scenes["qianxun_silent_choice"] = Scene(
            label="qianxun_silent_choice",
            background="clock_tower",
            dialogues=[
                Dialogue("", "我什么都没说，只是避开了千寻的目光。"),
                Dialogue("沈千寻", "……好吧，不说也没关系。", CharacterState.SAD),
                Dialogue("", "千寻的语气变得有些冷淡。"),
                Dialogue("沈千寻", "天快黑了，我们回去吧。"),
                Dialogue("", "回去的路上，千寻一直走在前面，没有回头看我一眼。"),
            ],
            auto_next="qianxun_drift",
        )
        
        self.scenes["qianxun_drift"] = Scene(
            label="qianxun_drift",
            background="classroom",
            dialogues=[
                Dialogue("", "之后千寻开始和我保持距离。"),
                Dialogue("", "她还是那个活泼开朗的转校生，但不再主动找我说话。"),
                Dialogue("", "有一天放学后，我看到她在校门口和一个陌生男子说话。"),
                Dialogue("", "千寻的表情很复杂，然后她跟着那个人上了车。"),
                Dialogue("", "第二天，千寻没有来学校。"),
                Dialogue("沈千寻（短信）", "林晓，我找到那个人了。他不是你。谢谢你这段时间的陪伴。"),
                Dialogue("", "我盯着手机屏幕，手指僵住了。"),
            ],
            auto_next="ending_qianxun_bad",
        )
        
        # ========== 结局场景 ==========
        # 雨萱好结局
        self.scenes["ending_yuxuan_good"] = Scene(
            label="ending_yuxuan_good",
            background="cherry_blossom",
            dialogues=[
                Dialogue("", "===== 结局：青梅竹马的心意 ====="),
                Dialogue("", "春天再次来临，樱色学园的樱花又开了。"),
                Dialogue("", "我和雨萱并肩坐在那棵老樱花树下。"),
                Dialogue("林雨萱", "一年了呢。从我们在一起到现在。", CharacterState.HAPPY),
                Dialogue("林晓", "感觉比一年长得多。毕竟我们从三岁就认识了。"),
                Dialogue("林雨萱", "是啊……可是感觉每一天都是新的。", CharacterState.BLUSH),
                Dialogue("林雨萱", "晓君，谢谢你选择了我。"),
                Dialogue("林晓", "该说谢谢的是我才对。谢谢你一直在我身边。"),
                Dialogue("", "樱花花瓣飘落在我们肩头，像是一场粉色的雪。"),
                Dialogue("", "这就是我和雨萱的故事。一个从青梅竹马到恋人的，平凡而珍贵的恋爱故事。"),
                Dialogue("", "⭐ 结局达成：雨萱路线·真心相印 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        # 雨萱普通结局
        self.scenes["ending_yuxuan_normal"] = Scene(
            label="ending_yuxuan_normal",
            background="classroom_sunset",
            dialogues=[
                Dialogue("", "===== 结局：最熟悉的陌生人 ====="),
                Dialogue("", "又是一个春天，樱色学园的樱花如约绽放。"),
                Dialogue("", "雨萱转到了隔壁班。我们在走廊上擦肩而过时，会礼貌地点点头。"),
                Dialogue("", "她有了新的朋友，我也有了新的生活。"),
                Dialogue("", "但每次看到樱花，我都会想起那个在公园里欲言又止的傍晚。"),
                Dialogue("", "想起她还没说完的那句话。"),
                Dialogue("", "青梅竹马的缘分，最终还是输给了我一时的犹豫。"),
                Dialogue("", "⭐ 结局：雨萱路线·未竟之言 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        # 雨萱坏结局
        self.scenes["ending_yuxuan_bad"] = Scene(
            label="ending_yuxuan_bad",
            background="park",
            dialogues=[
                Dialogue("", "===== 结局：分岔路口 ====="),
                Dialogue("", "雨萱主动申请了交换留学，去了一所很远的城市。"),
                Dialogue("", "她走的那天，甚至没有告诉我。"),
                Dialogue("", "我从妈妈口中得知这个消息时，她已经上了新干线。"),
                Dialogue("", "我跑到车站，但站台上早已空无一人。"),
                Dialogue("林晓", "……对不起，雨萱。"),
                Dialogue("", "有些话，一旦错过时机，就再也说不出口了。"),
                Dialogue("", "⭐ 结局：雨萱路线·错失韶华 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        # 苏瑾好结局
        self.scenes["ending_sujin_good"] = Scene(
            label="ending_sujin_good",
            background="library_sunset",
            dialogues=[
                Dialogue("", "===== 结局：融化冰山的暖阳 ====="),
                Dialogue("", "期末考试的成绩公布了。"),
                Dialogue("", "我的数学从62分提升到了89分，苏瑾依然是全校第一。"),
                Dialogue("苏瑾", "哼，总算没白费我那么多时间。", CharacterState.HAPPY),
                Dialogue("林晓", "多亏了苏老师。作为答谢，这个给你。"),
                Dialogue("", "我递给她一个精心包装的小盒子——一条银色手链，上面有一个小小的太阳挂饰。"),
                Dialogue("苏瑾", "……这是什么意思？", CharacterState.BLUSH),
                Dialogue("林晓", "意思是——你是照亮我的太阳。"),
                Dialogue("苏瑾", "……笨蛋。这种话，只许对我说。", CharacterState.BLUSH),
                Dialogue("", "苏瑾戴上那条手链，然后握住了我的手。"),
                Dialogue("", "她掌心的温度，比我想象中要温暖得多。"),
                Dialogue("", "⭐ 结局：苏瑾路线·冰山融化 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        self.scenes["ending_sujin_normal"] = Scene(
            label="ending_sujin_normal",
            background="classroom",
            dialogues=[
                Dialogue("", "===== 结局：分道扬镳 ====="),
                Dialogue("", "苏瑾如愿转入了理科实验班。"),
                Dialogue("", "我们的交集越来越少，偶尔在走廊遇到也只是点头致意。"),
                Dialogue("", "高考后，她考上了京都大学，我留在了本地。"),
                Dialogue("", "最后一次见面，是在毕业典礼上。"),
                Dialogue("苏瑾", "林晓，保重。", CharacterState.NEUTRAL),
                Dialogue("林晓", "你也是，苏会长。"),
                Dialogue("", "她微微一笑，转身走进了人群。"),
                Dialogue("", "那个笑容里，有感激，也有遗憾。"),
                Dialogue("", "⭐ 结局：苏瑾路线·平行线 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        self.scenes["ending_sujin_bad"] = Scene(
            label="ending_sujin_bad",
            background="classroom_rain",
            dialogues=[
                Dialogue("", "===== 结局：冰冷的墙 ====="),
                Dialogue("", "从那以后，苏瑾再也没有给我补过课。"),
                Dialogue("", "她把所有精力都放在了学生会工作上，眼神比以前更加冷漠。"),
                Dialogue("", "有一次我在走廊里和她打招呼，她只是淡淡地看了我一眼就离开了。"),
                Dialogue("", "我听说她最后去了国外的大学，连毕业典礼都没有参加。"),
                Dialogue("", "那座冰山，终究没有被任何人融化。"),
                Dialogue("", "⭐ 结局：苏瑾路线·永不融化 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        # 千寻好结局
        self.scenes["ending_qianxun_good"] = Scene(
            label="ending_qianxun_good",
            background="clock_tower_sunset",
            dialogues=[
                Dialogue("", "===== 结局：命运的重逢 ====="),
                Dialogue("", "又回到了那座老钟楼。"),
                Dialogue("", "不过这次，我们不是偷溜进来的——千寻正式向学校申请了钟楼的维护志愿者资格。"),
                Dialogue("沈千寻", "怎么样，这里的夕阳是不是全校最美的？", CharacterState.HAPPY),
                Dialogue("林晓", "确实。你是怎么发现的？"),
                Dialogue("沈千寻", "那还用说，当然是因为我在找你的路上，走遍了这座城市的每一个角落。"),
                Dialogue("沈千寻", "我找到了最美的风景，也找到了最重要的人。", CharacterState.BLUSH),
                Dialogue("林晓", "千寻……"),
                Dialogue("沈千寻", "所以林晓，你要对我负责。一辈子。", CharacterState.HAPPY),
                Dialogue("", "千寻伸出手，夕阳在她的指尖跳跃。"),
                Dialogue("", "我握住了那只手——十年前在河边，我也是这样把她拉上来的。"),
                Dialogue("", "命运的红线，终究没有断裂。"),
                Dialogue("", "⭐ 结局：千寻路线·命运红线 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        self.scenes["ending_qianxun_normal"] = Scene(
            label="ending_qianxun_normal",
            background="school_gate",
            dialogues=[
                Dialogue("", "===== 结局：未解的谜 ====="),
                Dialogue("", "千寻找到了她想找的人——但那个人不是我。"),
                Dialogue("", "有一天，她带着一个高年级的学长来到我面前。"),
                Dialogue("沈千寻", "林晓，就是这位学长！他的手上也有一样的疤痕！", CharacterState.HAPPY),
                Dialogue("", "我看着学长手上的疤痕，位置一模一样。"),
                Dialogue("", "那一刻我明白了——那天在河边的，不止我一个人跳下了水。"),
                Dialogue("", "真正的救命恩人，是这位学长。我只是在旁边帮忙拉了一把。"),
                Dialogue("沈千寻", "不过林晓！你也是我的恩人之一！以后我们还是好朋友！", CharacterState.HAPPY),
                Dialogue("", "千寻的笑容一如既往地灿烂。这样也好。"),
                Dialogue("", "⭐ 结局：千寻路线·恩人之谜 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        self.scenes["ending_qianxun_bad"] = Scene(
            label="ending_qianxun_bad",
            background="classroom_empty",
            dialogues=[
                Dialogue("", "===== 结局：错过即是永远 ====="),
                Dialogue("", "千寻再也没有回来。"),
                Dialogue("", "据说她转去了第九所学校，继续寻找那个救过她的人。"),
                Dialogue("", "空荡荡的教室里，属于她的那张桌子很快被搬走了。"),
                Dialogue("", "有时候我会想，如果当时我伸出手，说出真相，一切会不会不一样？"),
                Dialogue("", "但世界上没有后悔药。"),
                Dialogue("", "我只能祝福她——希望她终有一天能找到她想找的人。"),
                Dialogue("", "⭐ 结局：千寻路线·擦肩而过 ⭐"),
                Dialogue("", "--- 谢谢游玩「樱色学园」---"),
            ],
            auto_next="ending_credits",
        )
        
        self.scenes["ending_credits"] = Scene(
            label="ending_credits",
            background="black",
            dialogues=[
                Dialogue("", "====================================="),
                Dialogue("", "          「樱色学园」"),
                Dialogue("", "     Sakura Academy"),
                Dialogue("", ""),
                Dialogue("", "  像素风现代都市校园恋爱Galgame"),
                Dialogue("", ""),
                Dialogue("", "  制作：Marvis Studio"),
                Dialogue("", "  引擎：Pygame"),
                Dialogue("", ""),
                Dialogue("", "  感谢游玩！"),
                Dialogue("", ""),
                Dialogue("", "  按ESC退出游戏"),
                Dialogue("", "====================================="),
            ],
        )
    
    def start(self, label="start"):
        if label in self.scenes:
            self.current_scene = self.scenes[label]
            self.current_dialogue_index = 0
            self.showing_choices = False
            self.text_progress = 0
            self.is_text_animating = True
    
    def get_current_dialogue(self) -> Optional[Dialogue]:
        if self.current_scene and self.current_dialogue_index < len(self.current_scene.dialogues):
            return self.current_scene.dialogues[self.current_dialogue_index]
        return None
    
    def advance(self):
        """推进剧情"""
        if self.is_text_animating:
            self.text_progress = 999
            self.is_text_animating = False
            return True
        
        if self.showing_choices:
            return True  # 正在显示选择，不推进
        
        scene = self.current_scene
        if not scene:
            return False
        
        self.current_dialogue_index += 1
        
        # 当前场景对话结束
        if self.current_dialogue_index >= len(scene.dialogues):
            # 有选择分支
            if scene.choices:
                self.showing_choices = True
                self.choices = scene.choices
                self.selected_choice = 0
                return True
            
            # 自动跳转
            if scene.auto_next:
                self.start(scene.auto_next)
                return True
            
            return False
        
        self.text_progress = 0
        self.is_text_animating = True
        return True
    
    def select_choice(self, index):
        if not self.showing_choices or index >= len(self.choices):
            return
        
        choice = self.choices[index]
        
        # 应用好感度变化
        for char_name, change in choice.affection_changes.items():
            if char_name in CHARACTERS:
                CHARACTERS[char_name].affection += change
        
        # 跳转到对应场景
        self.showing_choices = False
        self.choices = []
        if choice.next_label:
            self.start(choice.next_label)


# ============ 背景渲染 ============
class BackgroundRenderer:
    """像素画风背景渲染"""
    
    COLORS = {
        "classroom": (255, 248, 220),        # 教室-暖黄
        "classroom_sunset": (255, 200, 140),  # 教室黄昏
        "classroom_empty": (230, 220, 200),   # 空教室
        "classroom_rain": (180, 190, 200),    # 雨天教室
        "school_gate": (200, 220, 240),       # 校门
        "school_gate_rain": (140, 150, 170),  # 雨天校门
        "street_sunset": (255, 180, 120),     # 黄昏街道
        "street_day": (220, 230, 240),        # 白天街道
        "street_rain": (120, 130, 150),       # 雨天街道
        "park": (180, 210, 160),              # 公园
        "park_night": (40, 50, 80),           # 夜晚公园
        "library": (210, 190, 160),           # 图书馆
        "library_sunset": (230, 180, 140),    # 图书馆黄昏
        "clock_tower": (180, 170, 160),       # 钟楼
        "clock_tower_sunset": (220, 170, 130),# 钟楼黄昏
        "rooftop_sunset": (255, 150, 100),    # 天台黄昏
        "cherry_blossom": (255, 220, 230),    # 樱花
        "amusement_park": (255, 230, 200),    # 游乐园
        "black": (0, 0, 0),
    }
    
    @classmethod
    def render(cls, surface, bg_name):
        bg_color = cls.COLORS.get(bg_name, (100, 100, 120))
        surface.fill(bg_color)
        
        # 根据背景类型添加像素细节
        if "classroom" in bg_name:
            cls.render_classroom(surface, bg_name)
        elif "school_gate" in bg_name:
            cls.render_school_gate(surface, bg_name)
        elif "street" in bg_name:
            cls.render_street(surface, bg_name)
        elif "park" in bg_name:
            cls.render_park(surface, bg_name)
        elif "library" in bg_name:
            cls.render_library(surface, bg_name)
        elif "clock_tower" in bg_name:
            cls.render_clock_tower(surface, bg_name)
        elif "rooftop" in bg_name:
            cls.render_rooftop(surface, bg_name)
        elif "cherry" in bg_name:
            cls.render_cherry_blossom(surface)
        elif "amusement" in bg_name:
            cls.render_amusement(surface, bg_name)
        
        # 雨天特效
        if "rain" in bg_name:
            cls.render_rain(surface)
    
    @classmethod
    def render_classroom(cls, surface, bg_name):
        # 地板
        PixelDrawer.draw_pixel_rect(surface, (180, 150, 120), (0, 480, WIDTH, 160), 6)
        # 窗户
        for i in range(3):
            wx = 100 + i * 300
            PixelDrawer.draw_pixel_rect(surface, LIGHT_BLUE, (wx, 80, 180, 200), 6)
            PixelDrawer.draw_pixel_outline(surface, WHITE, (wx, 80, 180, 200), 6)
            # 窗框十字
            PixelDrawer.draw_pixel_line(surface, WHITE, (wx+90, 80), (wx+90, 280), 4)
            PixelDrawer.draw_pixel_line(surface, WHITE, (wx, 180), (wx+180, 180), 4)
        # 黑板
        PixelDrawer.draw_pixel_rect(surface, (40, 60, 40), (300, 60, 400, 100), 6)
        # 课桌
        for i in range(5):
            dx = 150 + i * 150
            PixelDrawer.draw_pixel_rect(surface, BROWN, (dx, 400, 80, 40), 6)
    
    @classmethod
    def render_school_gate(cls, surface, bg_name):
        # 校门柱
        PixelDrawer.draw_pixel_rect(surface, GRAY, (300, 100, 60, 400), 6)
        PixelDrawer.draw_pixel_rect(surface, GRAY, (660, 100, 60, 400), 6)
        # 校门牌
        PixelDrawer.draw_pixel_rect(surface, WHITE, (350, 80, 320, 80), 6)
        PixelDrawer.draw_pixel_outline(surface, DARK_GRAY, (350, 80, 320, 80), 6)
        # 围墙
        PixelDrawer.draw_pixel_rect(surface, GRAY, (0, 200, 300, 40), 6)
        PixelDrawer.draw_pixel_rect(surface, GRAY, (720, 200, 304, 40), 6)
    
    @classmethod
    def render_street(cls, surface, bg_name):
        # 人行道
        PixelDrawer.draw_pixel_rect(surface, GRAY, (0, 440, WIDTH, 80), 6)
        # 路灯
        for i in range(3):
            lx = 100 + i * 350
            PixelDrawer.draw_pixel_rect(surface, DARK_GRAY, (lx+15, 250, 12, 200), 4)
            PixelDrawer.draw_pixel_rect(surface, YELLOW, (lx, 240, 42, 20), 4)
        # 建筑
        PixelDrawer.draw_pixel_rect(surface, (160, 160, 180), (0, 100, 200, 350), 8)
        PixelDrawer.draw_pixel_rect(surface, (140, 140, 160), (800, 120, 224, 330), 8)
    
    @classmethod
    def render_park(cls, surface, bg_name):
        # 草地
        PixelDrawer.draw_pixel_rect(surface, (80, 160, 80), (0, 400, WIDTH, 240), 8)
        # 树
        for i in range(4):
            tx = 80 + i * 230
            PixelDrawer.draw_pixel_rect(surface, BROWN, (tx+40, 280, 20, 150), 6)
            PixelDrawer.draw_pixel_rect(surface, (40, 120, 40), (tx-20, 180, 100, 100), 8)
        # 长椅
        PixelDrawer.draw_pixel_rect(surface, BROWN, (380, 440, 200, 30), 6)
        # 夜晚
        if "night" in bg_name:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 20, 60, 150))
            surface.blit(overlay, (0, 0))
    
    @classmethod
    def render_library(cls, surface, bg_name):
        # 书架
        for i in range(6):
            sx = 30 + i * 160
            PixelDrawer.draw_pixel_rect(surface, BROWN, (sx, 60, 120, 420), 6)
            for row in range(5):
                ry = 80 + row * 80
                PixelDrawer.draw_pixel_rect(surface, (200, 180, 140), (sx+10, ry, 100, 8), 3)
        # 窗户
        PixelDrawer.draw_pixel_rect(surface, LIGHT_BLUE, (400, 40, 200, 120), 6)
        # 桌子
        PixelDrawer.draw_pixel_rect(surface, (160, 120, 80), (350, 420, 300, 40), 6)
    
    @classmethod
    def render_clock_tower(cls, surface, bg_name):
        # 钟楼主体
        PixelDrawer.draw_pixel_rect(surface, (140, 120, 100), (380, 100, 260, 400), 8)
        # 钟面
        PixelDrawer.draw_pixel_rect(surface, WHITE, (440, 120, 140, 140), 6)
        PixelDrawer.draw_pixel_outline(surface, DARK_GRAY, (440, 120, 140, 140), 6)
        # 指针
        PixelDrawer.draw_pixel_line(surface, BLACK, (510, 190), (510, 140), 4)
        PixelDrawer.draw_pixel_line(surface, BLACK, (510, 190), (560, 200), 3)
        # 楼梯
        for i in range(8):
            sy = 500 - i * 30
            PixelDrawer.draw_pixel_rect(surface, GRAY, (200+i*30, sy, 30, 15), 4)
    
    @classmethod
    def render_rooftop(cls, surface, bg_name):
        # 天空
        PixelDrawer.draw_pixel_rect(surface, (255, 150, 100), (0, 0, WIDTH, 300), 8)
        # 围栏
        for x in range(0, WIDTH, 30):
            PixelDrawer.draw_pixel_rect(surface, GRAY, (x, 300, 15, 100), 4)
        PixelDrawer.draw_pixel_rect(surface, GRAY, (0, 300, WIDTH, 8), 4)
        # 地面
        PixelDrawer.draw_pixel_rect(surface, (180, 170, 160), (0, 400, WIDTH, 240), 8)
    
    @classmethod
    def render_cherry_blossom(cls, surface):
        # 地面
        PixelDrawer.draw_pixel_rect(surface, (120, 180, 120), (0, 400, WIDTH, 240), 8)
        # 樱花树
        PixelDrawer.draw_pixel_rect(surface, BROWN, (480, 200, 30, 250), 6)
        PixelDrawer.draw_pixel_rect(surface, PINK, (350, 80, 290, 180), 8)
        # 花瓣
        for _ in range(40):
            px = random.randint(0, WIDTH)
            py = random.randint(0, HEIGHT)
            pygame.draw.rect(surface, PINK, (px, py, 4, 4))
    
    @classmethod
    def render_amusement(cls, surface, bg_name):
        # 地面
        PixelDrawer.draw_pixel_rect(surface, (200, 220, 180), (0, 450, WIDTH, 190), 8)
        # 摩天轮
        cx, cy = 500, 250
        pygame.draw.circle(surface, GRAY, (cx, cy), 100, 6)
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            bx = int(cx + 100 * math.cos(rad))
            by = int(cy + 100 * math.sin(rad))
            PixelDrawer.draw_pixel_rect(surface, BLUE, (bx-10, by-10, 20, 20), 4)
        # 支柱
        PixelDrawer.draw_pixel_rect(surface, GRAY, (495, 350, 10, 120), 4)
    
    @classmethod
    def render_rain(cls, surface):
        for _ in range(80):
            rx = random.randint(0, WIDTH)
            ry = random.randint(0, HEIGHT)
            length = random.randint(10, 25)
            pygame.draw.line(surface, (200, 210, 230), (rx, ry), (rx-2, ry+length), 1)


# ============ 角色渲染 ============
class CharacterRenderer:
    """像素画风角色渲染"""
    
    @classmethod
    def render(cls, surface, char: Character, state: CharacterState, x: int, y: int):
        ps = 8  # 像素大小
        
        # 身体
        body_color = char.outfit_color
        # 连衣裙/校服
        PixelDrawer.draw_pixel_rect(surface, body_color, (x-25, y+120, 50, 140), ps)
        # 衣领
        PixelDrawer.draw_pixel_rect(surface, WHITE, (x-15, y+120, 30, 12), ps)
        # 领结
        PixelDrawer.draw_pixel_rect(surface, RED, (x-6, y+120, 12, 16), ps)
        
        # 手臂
        arm_color = char.skin_color
        PixelDrawer.draw_pixel_rect(surface, arm_color, (x-40, y+130, 15, 80), ps)
        PixelDrawer.draw_pixel_rect(surface, arm_color, (x+25, y+130, 15, 80), ps)
        
        # 头部
        PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x-30, y, 60, 70), ps)
        
        # 头发
        hair_color = char.hair_color
        PixelDrawer.draw_pixel_rect(surface, hair_color, (x-35, y-10, 70, 40), ps)
        # 侧发
        PixelDrawer.draw_pixel_rect(surface, hair_color, (x-35, y+10, 10, 60), ps)
        PixelDrawer.draw_pixel_rect(surface, hair_color, (x+25, y+10, 10, 60), ps)
        
        # 眼睛
        eye_color = char.eye_color
        eye_y = y + 25
        # 左眼
        PixelDrawer.draw_pixel_rect(surface, WHITE, (x-22, eye_y, 14, 10), ps//2)
        PixelDrawer.draw_pixel_rect(surface, eye_color, (x-20, eye_y+2, 8, 6), ps//2)
        PixelDrawer.draw_pixel_rect(surface, BLACK, (x-18, eye_y+3, 4, 4), ps//2)
        # 右眼
        PixelDrawer.draw_pixel_rect(surface, WHITE, (x+8, eye_y, 14, 10), ps//2)
        PixelDrawer.draw_pixel_rect(surface, eye_color, (x+12, eye_y+2, 8, 6), ps//2)
        PixelDrawer.draw_pixel_rect(surface, BLACK, (x+14, eye_y+3, 4, 4), ps//2)
        
        # 根据表情调整
        if state == CharacterState.HAPPY:
            # 开心时闭眼
            PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x-22, eye_y+5, 14, 4), ps//2)
            PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x+8, eye_y+5, 14, 4), ps//2)
            PixelDrawer.draw_pixel_rect(surface, eye_color, (x-22, eye_y, 14, 4), ps//2)
            PixelDrawer.draw_pixel_rect(surface, eye_color, (x+8, eye_y, 14, 4), ps//2)
            # 微笑嘴
            PixelDrawer.draw_pixel_rect(surface, RED, (x-12, y+50, 24, 6), ps//2)
        elif state == CharacterState.BLUSH:
            # 脸红
            PixelDrawer.draw_pixel_rect(surface, PINK, (x-25, y+35, 10, 8), ps//2)
            PixelDrawer.draw_pixel_rect(surface, PINK, (x+15, y+35, 10, 8), ps//2)
            # 害羞嘴
            PixelDrawer.draw_pixel_rect(surface, RED, (x-6, y+52, 12, 5), ps//2)
        elif state == CharacterState.SAD:
            # 悲伤眼
            PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x-22, eye_y, 14, 5), ps//2)
            PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x+8, eye_y, 14, 5), ps//2)
            # 向下嘴
            PixelDrawer.draw_pixel_rect(surface, RED, (x-10, y+55, 20, 5), ps//2)
        elif state == CharacterState.ANGRY:
            # 皱眉
            PixelDrawer.draw_pixel_rect(surface, DARK_GRAY, (x-22, eye_y-2, 14, 4), ps//2)
            PixelDrawer.draw_pixel_rect(surface, DARK_GRAY, (x+8, eye_y-2, 14, 4), ps//2)
        elif state == CharacterState.SHY:
            PixelDrawer.draw_pixel_rect(surface, PINK, (x-20, y+35, 8, 6), ps//2)
            PixelDrawer.draw_pixel_rect(surface, PINK, (x+12, y+35, 8, 6), ps//2)
        elif state == CharacterState.SHOCK:
            # 震惊表情
            PixelDrawer.draw_pixel_rect(surface, WHITE, (x-22, eye_y-2, 14, 14), ps//2)
            PixelDrawer.draw_pixel_rect(surface, char.eye_color, (x-18, eye_y, 8, 8), ps//2)
            PixelDrawer.draw_pixel_rect(surface, WHITE, (x+8, eye_y-2, 14, 14), ps//2)
            PixelDrawer.draw_pixel_rect(surface, char.eye_color, (x+12, eye_y, 8, 8), ps//2)
            # 张大的嘴
            PixelDrawer.draw_pixel_rect(surface, RED, (x-6, y+50, 12, 10), ps//2)
            PixelDrawer.draw_pixel_rect(surface, BLACK, (x-2, y+52, 4, 6), ps//2)
        else:
            # 普通嘴
            PixelDrawer.draw_pixel_rect(surface, RED, (x-8, y+50, 16, 5), ps//2)
        
        # 裙子细节
        PixelDrawer.draw_pixel_rect(surface, (min(body_color[0]+40, 255), min(body_color[1]+40, 255), min(body_color[2]+40, 255)), 
                                    (x-25, y+200, 50, 12), ps)
        
        # 腿
        PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x-18, y+260, 14, 100), ps)
        PixelDrawer.draw_pixel_rect(surface, char.skin_color, (x+4, y+260, 14, 100), ps)
        
        # 鞋
        PixelDrawer.draw_pixel_rect(surface, DARK_GRAY, (x-20, y+350, 18, 14), ps)
        PixelDrawer.draw_pixel_rect(surface, DARK_GRAY, (x+2, y+350, 18, 14), ps)
    
    @classmethod
    def render_player(cls, surface, x, y):
        """渲染主角（简化的男性角色）"""
        ps = 8
        # 身体-校服
        PixelDrawer.draw_pixel_rect(surface, (40, 50, 70), (x-25, y+120, 50, 130), ps)
        # 领带
        PixelDrawer.draw_pixel_rect(surface, RED, (x-4, y+120, 8, 30), ps)
        # 手臂
        PixelDrawer.draw_pixel_rect(surface, SKIN, (x-40, y+130, 15, 70), ps)
        PixelDrawer.draw_pixel_rect(surface, SKIN, (x+25, y+130, 15, 70), ps)
        # 头
        PixelDrawer.draw_pixel_rect(surface, SKIN, (x-28, y, 56, 65), ps)
        # 短发
        PixelDrawer.draw_pixel_rect(surface, HAIR_BLACK, (x-32, y-8, 64, 35), ps)
        # 眼睛
        PixelDrawer.draw_pixel_rect(surface, WHITE, (x-20, y+25, 12, 8), ps//2)
        PixelDrawer.draw_pixel_rect(surface, BLUE, (x-18, y+27, 6, 4), ps//2)
        PixelDrawer.draw_pixel_rect(surface, WHITE, (x+8, y+25, 12, 8), ps//2)
        PixelDrawer.draw_pixel_rect(surface, BLUE, (x+10, y+27, 6, 4), ps//2)
        # 嘴
        PixelDrawer.draw_pixel_rect(surface, RED, (x-6, y+48, 12, 4), ps//2)
        # 腿
        PixelDrawer.draw_pixel_rect(surface, (40, 50, 70), (x-16, y+250, 12, 90), ps)
        PixelDrawer.draw_pixel_rect(surface, (40, 50, 70), (x+4, y+250, 12, 90), ps)
        # 鞋
        PixelDrawer.draw_pixel_rect(surface, BLACK, (x-18, y+330, 16, 12), ps)
        PixelDrawer.draw_pixel_rect(surface, BLACK, (x+2, y+330, 16, 12), ps)


# ============ UI 渲染 ============
class UIRenderer:
    """对话框和UI渲染"""
    
    @classmethod
    def render_dialogue_box(cls, surface, dialogue: Dialogue, text_progress: float):
        # 对话框背景
        box_rect = pygame.Rect(40, 430, WIDTH-80, 190)
        pygame.draw.rect(surface, (20, 20, 40, 230), box_rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, box_rect, 3, border_radius=8)
        
        # 对话框内部像素边框
        PixelDrawer.draw_pixel_outline(surface, LIGHT_GRAY, 
                                       (48, 438, WIDTH-96, 174), 4)
        
        # 说话者名字
        if dialogue.speaker:
            name_surf = FONT_NAME.render(dialogue.speaker, True, YELLOW)
            name_bg = pygame.Rect(60, 420, name_surf.get_width()+20, 28)
            pygame.draw.rect(surface, (40, 40, 60), name_bg, border_radius=4)
            pygame.draw.rect(surface, YELLOW, name_bg, 2, border_radius=4)
            surface.blit(name_surf, (70, 423))
        
        # 渲染文本（逐字显示效果）
        full_text = dialogue.text
        visible_chars = min(int(text_progress), len(full_text))
        visible_text = full_text[:visible_chars]
        
        # 文本换行
        words = visible_text
        max_width = WIDTH - 120
        lines = []
        current_line = ""
        for char in words:
            test_line = current_line + char
            if FONT_DIALOGUE.size(test_line)[0] > max_width and current_line:
                lines.append(current_line)
                current_line = char
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)
        
        # 渲染文本行
        for i, line in enumerate(lines[-4:]):
            text_surf = FONT_DIALOGUE.render(line, True, WHITE)
            surface.blit(text_surf, (70, 455 + i * 32))
        
        # 继续提示
        if text_progress >= len(full_text) and not text_progress > 999:
            hint_alpha = 128 + int(64 * math.sin(pygame.time.get_ticks() / 500))
            hint_alpha = max(0, min(255, hint_alpha))
            hint_surf = FONT_SMALL.render("▼ 点击继续", True, WHITE)
            hint_surf.set_alpha(hint_alpha)
            surface.blit(hint_surf, (WIDTH - 180, 595))
    
    @classmethod
    def render_choices(cls, surface, choices: List[Choice], selected: int, sm: SceneManager):
        """渲染选择分支"""
        # 半透明背景
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # 选择标题
        title_surf = FONT_TITLE.render("—— 选择 ——", True, YELLOW)
        title_rect = title_surf.get_rect(center=(WIDTH//2, 120))
        surface.blit(title_surf, title_rect)
        
        # 选择项
        for i, choice in enumerate(choices):
            is_selected = (i == selected)
            box_width = 600
            box_height = 55
            box_x = WIDTH//2 - box_width//2
            box_y = 180 + i * 75
            
            bg_color = (60, 60, 100) if is_selected else (30, 30, 50)
            border_color = YELLOW if is_selected else LIGHT_GRAY
            
            choice_rect = pygame.Rect(box_x, box_y, box_width, box_height)
            pygame.draw.rect(surface, bg_color, choice_rect, border_radius=6)
            pygame.draw.rect(surface, border_color, choice_rect, 3, border_radius=6)
            
            # 选择文字
            idx_text = f"{i+1}. {choice.text}"
            text_color = YELLOW if is_selected else WHITE
            text_surf = FONT_CHOICE.render(idx_text, True, text_color)
            text_rect = text_surf.get_rect(center=(WIDTH//2, box_y + box_height//2))
            surface.blit(text_surf, text_rect)
            
            # 好感度提示
            if choice.affection_changes and is_selected:
                aff_texts = []
                for char_name, change in choice.affection_changes.items():
                    if char_name in CHARACTERS:
                        sign = "+" if change > 0 else ""
                        aff_texts.append(f"{CHARACTERS[char_name].name}好感 {sign}{change}")
                if aff_texts:
                    aff_surf = FONT_SMALL.render(" | ".join(aff_texts), True, PINK)
                    surface.blit(aff_surf, (box_x + 15, box_y + box_height + 5))
        
        # 操作提示
        hint_surf = FONT_SMALL.render("↑↓ 选择  ENTER 确认", True, LIGHT_GRAY)
        surface.blit(hint_surf, (WIDTH//2 - 80, 570))
    
    @classmethod
    def render_affection_bar(cls, surface, char_name: str, affection: int, x: int, y: int):
        """渲染好感度条"""
        bar_width = 150
        bar_height = 14
        ps = 4
        
        # 标签
        name_surf = FONT_SMALL.render(char_name, True, WHITE)
        surface.blit(name_surf, (x, y-18))
        
        # 背景
        PixelDrawer.draw_pixel_rect(surface, DARK_GRAY, (x, y, bar_width, bar_height), ps)
        PixelDrawer.draw_pixel_outline(surface, LIGHT_GRAY, (x, y, bar_width, bar_height), ps)
        
        # 填充
        fill_width = int((affection / 100) * bar_width)
        if fill_width > 0:
            fill_color = PINK if affection >= 50 else LIGHT_BLUE
            PixelDrawer.draw_pixel_rect(surface, fill_color, (x, y, fill_width, bar_height), ps)
        
        # 数值
        val_surf = FONT_SMALL.render(f"{affection}/100", True, WHITE)
        surface.blit(val_surf, (x+bar_width+8, y-2))
    
    @classmethod
    def render_game_title(cls, surface):
        """渲染标题画面"""
        surface.fill((20, 20, 40))
        
        # 樱花装饰
        for _ in range(50):
            px = random.randint(0, WIDTH)
            py = random.randint(0, HEIGHT)
            pygame.draw.rect(surface, PINK, (px, py, 4, 4))
        
        # 标题
        title1 = FONT_TITLE.render("  樱 色 学 园  ", True, PINK)
        title_rect1 = title1.get_rect(center=(WIDTH//2, 200))
        PixelDrawer.draw_pixel_outline(surface, WHITE, 
                                       (title_rect1.x-10, title_rect1.y-10, title_rect1.w+20, title_rect1.h+20), 4)
        surface.blit(title1, title_rect1)
        
        subtitle = FONT_DIALOGUE.render("Sakura Academy", True, LIGHT_GRAY)
        sub_rect = subtitle.get_rect(center=(WIDTH//2, 260))
        surface.blit(subtitle, sub_rect)
        
        # 副标题
        desc = FONT_SMALL.render("像素画风 · 校园恋爱 · 多结局视觉小说", True, LIGHT_GRAY)
        desc_rect = desc.get_rect(center=(WIDTH//2, 310))
        surface.blit(desc, desc_rect)
        
        # 角色预览
        CharacterRenderer.render(surface, CHARACTERS["yuxuan"], CharacterState.HAPPY, 200, 350)
        CharacterRenderer.render(surface, CHARACTERS["sujin"], CharacterState.NEUTRAL, 512, 350)
        CharacterRenderer.render(surface, CHARACTERS["qianxun"], CharacterState.HAPPY, 820, 350)
        
        # 角色名标签
        for name, x_pos in [("林雨萱", 200), ("苏瑾", 512), ("沈千寻", 820)]:
            label = FONT_DIALOGUE.render(name, True, WHITE)
            label_rect = label.get_rect(center=(x_pos, 540))
            surface.blit(label, label_rect)
        
        # 开始提示
        blink = 128 + int(64 * math.sin(pygame.time.get_ticks() / 600))
        start_text = FONT_DIALOGUE.render("按 ENTER 开始游戏", True, YELLOW)
        start_text.set_alpha(max(0, min(255, blink)))
        start_rect = start_text.get_rect(center=(WIDTH//2, 590))
        surface.blit(start_text, start_rect)


# ============ 游戏主类 ============
class Game:
    def __init__(self):
        self.scene_manager = SceneManager()
        self.state = "title"  # title, playing, ended
        self.background_name = "classroom"
        self.current_character = None
        self.current_state = CharacterState.NEUTRAL
        self.particles = ParticleManager()
    
    def start_game(self):
        self.state = "playing"
        self.scene_manager.start("start")
    
    def update(self):
        if self.state == "playing":
            self.particles.update()
            if self.scene_manager.is_text_animating:
                self.scene_manager.text_progress += self.scene_manager.text_speed
                if self.scene_manager.text_progress >= len(self.scene_manager.get_current_dialogue().text):
                    self.scene_manager.is_text_animating = False
        
        # 更新背景
        if self.scene_manager.current_scene:
            self.background_name = self.scene_manager.current_scene.background
    
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            
            if self.state == "title":
                if event.key == pygame.K_RETURN:
                    self.start_game()
            
            elif self.state == "playing":
                if self.scene_manager.showing_choices:
                    if event.key == pygame.K_UP:
                        self.scene_manager.selected_choice = max(0, self.scene_manager.selected_choice - 1)
                    elif event.key == pygame.K_DOWN:
                        self.scene_manager.selected_choice = min(
                            len(self.scene_manager.choices) - 1, 
                            self.scene_manager.selected_choice + 1
                        )
                    elif event.key == pygame.K_RETURN:
                        self.scene_manager.select_choice(self.scene_manager.selected_choice)
                    return True
                
                if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                    self.scene_manager.advance()
                    return True
        
        return True
    
    def render(self, surface):
        if self.state == "title":
            UIRenderer.render_game_title(surface)
            return
        
        # 渲染背景
        BackgroundRenderer.render(surface, self.background_name)
        
        # 樱花粒子效果
        self.particles.render(surface)
        
        if self.state == "playing":
            # 获取当前对话
            dialogue = self.scene_manager.get_current_dialogue()
            
            # 渲染角色
            if dialogue:
                speaker = dialogue.speaker
                state = dialogue.character_state
                
                if speaker == "林雨萱":
                    CharacterRenderer.render(surface, CHARACTERS["yuxuan"], state, 220, 70)
                    self.current_character = "yuxuan"
                elif speaker == "苏瑾":
                    CharacterRenderer.render(surface, CHARACTERS["sujin"], state, 220, 70)
                    self.current_character = "sujin"
                elif speaker == "沈千寻":
                    CharacterRenderer.render(surface, CHARACTERS["qianxun"], state, 220, 70)
                    self.current_character = "qianxun"
                elif speaker == "林晓":
                    CharacterRenderer.render_player(surface, 220, 70)
                    self.current_character = "player"
                elif speaker == "":
                    # 旁白，不渲染角色
                    pass
                
                # 渲染对话框
                if not self.scene_manager.showing_choices:
                    UIRenderer.render_dialogue_box(surface, dialogue, self.scene_manager.text_progress)
            
            # 渲染选择
            if self.scene_manager.showing_choices:
                UIRenderer.render_choices(
                    surface, 
                    self.scene_manager.choices, 
                    self.scene_manager.selected_choice,
                    self.scene_manager
                )
            
            # 渲染好感度条
            y_base = 8
            for char_name, color in [("yuxuan", GREEN), ("sujin", PURPLE), ("qianxun", ORANGE)]:
                char = CHARACTERS[char_name]
                UIRenderer.render_affection_bar(
                    surface, char.name, char.affection,
                    WIDTH - 200, y_base
                )
                y_base += 28
        
        elif self.state == "ended":
            # 游戏结束
            end_text = FONT_TITLE.render("感谢游玩！", True, WHITE)
            end_rect = end_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            surface.blit(end_text, end_rect)


# ============ 主循环 ============
def main():
    game = Game()
    running = True
    
    while running:
        for event in pygame.event.get():
            running = game.handle_event(event)
        
        game.update()
        game.render(SCREEN)
        pygame.display.flip()
        CLOCK.tick(FPS)
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
