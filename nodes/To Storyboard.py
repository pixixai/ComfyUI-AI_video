import json

class ShotsToStoryboard:
    """
    动态接收多个分镜输入，自动分配 ID 并输出标准 JSON 脚本
    """
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {},
            "optional": {
                # 默认提供第一个插槽，后续由 JS 动态增加
                "shot_1": ("SHOT",),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("shots_json",)
    FUNCTION = "execute"
    CATEGORY = "AI-Video"

    def execute(self, **kwargs):
        shots_list = []
        
        # 获取所有以 shot_ 开头的输入并排序
        shot_keys = [k for k in kwargs.keys() if k.startswith("shot_")]
        # 按照序号排序，确保 shot_1 在 shot_2 前面
        sorted_keys = sorted(shot_keys, key=lambda x: int(x.split('_')[1]))
        
        current_id = 1
        for key in sorted_keys:
            shot_data = kwargs[key]
            if shot_data is not None:
                # 复制数据并注入自动分配的 id
                final_shot = shot_data.copy()
                final_shot["id"] = current_id
                shots_list.append(final_shot)
                current_id += 1
        
        # 序列化为 JSON 字符串
        return (json.dumps(shots_list, ensure_ascii=False, indent=4),)

NODE_CLASS_MAPPINGS = {
    "ShotsToStoryboard": ShotsToStoryboard
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ShotsToStoryboard": "📜 Shots To Storyboard (JSON)"
}