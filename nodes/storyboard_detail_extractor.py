import json

class StoryboardDetailExtractor:
    """
    分镜图提示词细节提取器 (Storyboard Detail Extractor)
    功能：从 shots_prompt 的 JSON 数组中提取特定字段（index, summary, prompt），
    并将它们分别作为独立的 JSON 列表输出。
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "shots_prompt": ("STRING", {"forceInput": True}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("index", "summary", "prompt")
    FUNCTION = "extract_details"
    CATEGORY = "AI-Video"

    def extract_details(self, shots_prompt):
        try:
            # 解析输入的 JSON 列表
            shots_list = json.loads(shots_prompt)
            
            if not isinstance(shots_list, list):
                # 如果输入不是列表，尝试修复或报错
                if isinstance(shots_list, dict):
                    shots_list = [shots_list]
                else:
                    raise ValueError("输入数据不是有效的 JSON 数组格式。")

            # 提取各个字段
            indices = []
            summaries = []
            prompts = []

            for shot in shots_list:
                if not isinstance(shot, dict):
                    continue
                # 提取镜号
                indices.append(str(shot.get("index", "")))
                # 提取摘要
                summaries.append(shot.get("summary", ""))
                # 提取绘画提示词 (关键字段)
                prompts.append(shot.get("prompt", ""))

            # 将结果转换为纯净的 JSON 数组字符串输出
            index_json = json.dumps(indices, ensure_ascii=False)
            summary_json = json.dumps(summaries, ensure_ascii=False)
            prompt_json = json.dumps(prompts, ensure_ascii=False)

            return (index_json, summary_json, prompt_json)

        except Exception as e:
            error_msg = json.dumps([f"解析错误: {str(e)}"], ensure_ascii=False)
            return (error_msg, error_msg, error_msg)

# 注册节点
NODE_CLASS_MAPPINGS = {
    "StoryboardDetailExtractor": StoryboardDetailExtractor
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "StoryboardDetailExtractor": "分镜图提示词细节提取器"
}