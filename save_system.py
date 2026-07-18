"""
像素风Galgame存档管理系统
"""
import os
import json
import pickle
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime

SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saves")
MAX_SLOTS = 20


@dataclass
class SaveData:
    slot: int
    label: str
    background: str
    current_dialogue_index: int
    affections: Dict[str, int]
    flags: Dict[str, bool]
    timestamp: str
    description: str = ""


class SaveManager:
    def __init__(self):
        os.makedirs(SAVE_DIR, exist_ok=True)
    
    def get_save_path(self, slot):
        return os.path.join(SAVE_DIR, f"save_{slot}.sav")
    
    def save(self, slot, scene_manager, characters, description=""):
        data = SaveData(
            slot=slot,
            label=scene_manager.current_scene.label if scene_manager.current_scene else "start",
            background=scene_manager.current_scene.background if scene_manager.current_scene else "classroom",
            current_dialogue_index=scene_manager.current_dialogue_index,
            affections={},
            flags=dict(scene_manager.flags),
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
            description=description,
        )
        
        for name, char in characters.items():
            if name != "player":
                data.affections[name] = char.affection
        
        with open(self.get_save_path(slot), "wb") as f:
            pickle.dump(data, f)
        
        return data
    
    def load(self, slot, scene_manager, characters):
        path = self.get_save_path(slot)
        if not os.path.exists(path):
            return None
        
        with open(path, "rb") as f:
            data = pickle.load(f)
        
        for name, aff in data.affections.items():
            if name in characters:
                characters[name].affection = aff
        
        scene_manager.flags = dict(data.flags)
        scene_manager.start(data.label)
        scene_manager.current_dialogue_index = data.current_dialogue_index
        scene_manager.text_progress = 0
        scene_manager.is_text_animating = True
        
        return data
    
    def list_saves(self) -> List[Optional[SaveData]]:
        saves = [None] * MAX_SLOTS
        for i in range(MAX_SLOTS):
            path = self.get_save_path(i)
            if os.path.exists(path):
                try:
                    with open(path, "rb") as f:
                        saves[i] = pickle.load(f)
                except:
                    saves[i] = None
        return saves
    
    def delete_save(self, slot):
        path = self.get_save_path(slot)
        if os.path.exists(path):
            os.remove(path)
    
    def has_saves(self) -> bool:
        for i in range(MAX_SLOTS):
            if os.path.exists(self.get_save_path(i)):
                return True
        return False
