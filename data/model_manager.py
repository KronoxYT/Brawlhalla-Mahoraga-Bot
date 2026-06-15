import os
import json
import time
import shutil
from typing import Dict, List, Optional
from config import config

class ModelManager:
    def __init__(self):
        self.models_dir = config.models_dir
        self.backups_dir = os.path.join(config.models_dir, "backups")
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.backups_dir, exist_ok=True)

    def save_model(self, model, name: str, metadata: Dict = None) -> str:
        model_path = os.path.join(self.models_dir, f"{name}")
        model.save(model_path)
        meta_path = os.path.join(self.models_dir, f"{name}_meta.json")
        meta = {
            "name": name,
            "timestamp": time.time(),
            "metadata": metadata or {},
        }
        with open(meta_path, "w") as f:
            json.dump(meta, f, indent=2)
        return model_path

    def load_model(self, name: str):
        from stable_baselines3 import PPO
        model_path = os.path.join(self.models_dir, name)
        if os.path.exists(model_path):
            return PPO.load(model_path)
        return None

    def delete_model(self, name: str):
        model_path = os.path.join(self.models_dir, name)
        meta_path = os.path.join(self.models_dir, f"{name}_meta.json")
        if os.path.exists(model_path):
            if os.path.isdir(model_path):
                shutil.rmtree(model_path)
            else:
                os.remove(model_path)
        if os.path.exists(meta_path):
            os.remove(meta_path)

    def backup_model(self, name: str) -> Optional[str]:
        model_path = os.path.join(self.models_dir, name)
        if os.path.exists(model_path):
            backup_path = os.path.join(self.backups_dir, f"{name}_{int(time.time())}")
            if os.path.isdir(model_path):
                shutil.copytree(model_path, backup_path)
            else:
                shutil.copy2(model_path, backup_path)
            return backup_path
        return None

    def list_models(self) -> List[Dict]:
        models = []
        for item in os.listdir(self.models_dir):
            if item.endswith("_meta.json"):
                meta_path = os.path.join(self.models_dir, item)
                try:
                    with open(meta_path, "r") as f:
                        meta = json.load(f)
                    models.append(meta)
                except (json.JSONDecodeError, IOError):
                    pass
        return sorted(models, key=lambda x: x.get("timestamp", 0), reverse=True)

    def get_latest_model(self) -> Optional[str]:
        models = self.list_models()
        if models:
            return models[0]["name"]
        return None

    def get_model_info(self, name: str) -> Optional[Dict]:
        meta_path = os.path.join(self.models_dir, f"{name}_meta.json")
        if os.path.exists(meta_path):
            with open(meta_path, "r") as f:
                return json.load(f)
        return None

    def auto_save(self, model, mahoraga_state: Dict, step: int):
        name = f"mahoraga_step_{step}"
        return self.save_model(model, name, mahoraga_state)

    def rotate_models(self, max_models: int = 5):
        models = self.list_models()
        if len(models) > max_models:
            for model in models[max_models:]:
                self.delete_model(model["name"])
