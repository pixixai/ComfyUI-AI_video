import json
import logging

class ShotDetailExtractor:
    """
    分镜细节提取器：从 shots_json 中提取 framing, content, audio, duration 字段。
    输出格式均为 JSON 列表字符串。
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "shots_json": ("STRING", {"multiline": True, "forceInput": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("framing", "content", "audio", "duration")
    
    FUNCTION = "extract_details"
    CATEGORY = "AI-Video"

    def extract_details(self, shots_json):
        try:
            # 加载输入的 JSON 字符串
            data = json.loads(shots_json)
            if not isinstance(data, list):
                return ("[]", "[]", "[]", "[]")
            
            # 提取字段映射
            # shot_type -> framing
            framing_list = [item.get('shot_type', 'N/A') for item in data]
            # content -> content
            content_list = [item.get('content', 'N/A') for item in data]
            # audio -> audio
            audio_list = [item.get('audio', 'N/A') for item in data]
            # duration -> duration
            duration_list = [item.get('duration', 'N/A') for item in data]

            # 重新封装为 JSON 列表输出
            res_framing = json.dumps(framing_list, ensure_ascii=False, indent=2)
            res_content = json.dumps(content_list, ensure_ascii=False, indent=2)
            res_audio = json.dumps(audio_list, ensure_ascii=False, indent=2)
            res_duration = json.dumps(duration_list, ensure_ascii=False, indent=2)

            return (res_framing, res_content, res_audio, res_duration)

        except Exception as e:
            error_msg = f"Extraction Error: {str(e)}"
            return (error_msg, "[]", "[]", "[]")

# 导出节点映射
NODE_CLASS_MAPPINGS = {
    "ShotDetailExtractor": ShotDetailExtractor
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ShotDetailExtractor": "🔍 分镜细节提取器"
}