import json
import torch
import numpy as np
from PIL import Image
import folder_paths
import os
import random

class StoryboardGridPreview:
    """
    分镜总览预览器 (Lite版)：
    1. 移除后端大图拼接功能，大幅降低显存和 CPU 占用。
    2. 专注于 UI 交互预览与单张分镜流转。
    """
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                "shots_json": ("STRING", {"forceInput": True}),
                "shot_index": ("INT", {"default": 0, "min": 0, "max": 999}),
                "columns": ("INT", {"default": 4, "min": 1, "max": 12, "step": 1}),
            }
        }

    # 修改：移除了第一个 IMAGE 输出 (原 grid_image)
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("single_shot_image", "shot_prompt")
    FUNCTION = "render_all"
    OUTPUT_NODE = True
    CATEGORY = "AI-Video"

    def render_all(self, images, shots_json, shot_index, columns):
        # 1. 安全解析 JSON
        try:
            shots = json.loads(shots_json)
            if not isinstance(shots, list):
                shots = [shots]
        except Exception as e:
            print(f"StoryboardGridPreview JSON error: {e}")
            shots = []

        batch_size = images.shape[0]
        temp_dir = folder_paths.get_temp_directory()
        grid_data_for_ui = []
        
        # 2. 遍历处理：保存临时图供前端显示，并提取元数据
        for i in range(batch_size):
            # 转换图片用于保存临时文件
            img_tensor = images[i]
            i_np = 255. * img_tensor.cpu().numpy()
            orig_pil = Image.fromarray(np.clip(i_np, 0, 255).astype(np.uint8))
            
            # 获取对应的分镜数据
            shot_data = shots[i] if i < len(shots) else {}
            
            # 保存临时文件 (前端 img 标签需要引用这个文件)
            filename = f"grid_preview_{random.randint(0, 1000000)}.png"
            orig_pil.save(os.path.join(temp_dir, filename))
            
            # 构建传给前端的数据对象
            item = {
                "url": f"/view?filename={filename}&type=temp&subfolder=",
                "id": shot_data.get("id", i + 1),
                "framing": shot_data.get("framing", "未知景别"),
                "content": shot_data.get("content", "无内容描述"),
                "audio": shot_data.get("audio", "-"),
                "duration": shot_data.get("duration", 0)
            }
            grid_data_for_ui.append(item)

        # 3. 准备输出数据
        # 确保索引不越界
        idx = max(0, min(shot_index, batch_size - 1)) if batch_size > 0 else 0
        
        # 输出1: 选中的单张分镜图
        single_img_out = images[idx:idx+1]
        
        # 输出2: 对应的提示词
        target_shot = shots[idx] if idx < len(shots) else {}
        shot_prompt = f"{target_shot.get('framing', '')}, {target_shot.get('content', '')}"

        # 返回结果
        # ui 字典中的 columns 仍然保留，因为前端 CSS Grid 布局需要它
        return {
            "ui": {
                "grid_data": grid_data_for_ui,
                "columns": [max(1, columns)]
            }, 
            "result": (single_img_out, shot_prompt)
        }

NODE_CLASS_MAPPINGS = {"StoryboardGridPreview": StoryboardGridPreview}
NODE_DISPLAY_NAME_MAPPINGS = {"StoryboardGridPreview": "📊 分镜图文总览表"}