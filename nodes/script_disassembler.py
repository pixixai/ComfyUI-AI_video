import json
import logging

class ScriptDisassembler:
    """
    脚本拆解器：解析 AI 生成的结构化 JSON 分镜脚本。
    输出端口：剧本内容、场景、主体、风格、分镜JSON。
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "json_input": ("STRING", {"multiline": True, "placeholder": "粘贴 AI 生成的 JSON 脚本..."}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("script_content", "scene", "subject", "style", "shots_json")
    
    FUNCTION = "parse_json"
    CATEGORY = "AI-Video"

    def _get_compatible_data(self, data, plural_key, singular_key):
        """
        兼容性获取逻辑：处理单复数 Key 并格式化为带序号的列表字符串。
        """
        val = data.get(plural_key)
        if val is None:
            val = data.get(singular_key)
        
        if val is None:
            return "N/A"
        
        if isinstance(val, str):
            return f"[1] {val}"
        
        if isinstance(val, list):
            if not val:
                return "N/A"
            return "\n\n".join([f"[{i+1}] {item}" for i, item in enumerate(val)])
        
        return str(val)

    def parse_json(self, json_input):
        try:
            # 净化输入数据
            clean_input = json_input.strip()
            if clean_input.startswith("```json"):
                clean_input = clean_input[7:]
            if clean_input.endswith("```"):
                clean_input = clean_input[:-3]
            clean_input = clean_input.strip()

            if not clean_input:
                return ("Input is empty", "N/A", "N/A", "N/A", "[]")

            data = json.loads(clean_input)

            # 提取信息
            overview = data.get("script_overview", "N/A")
            message = data.get("message", "N/A")
            script_content = f"【剧本概述】\n{overview}\n\n【核心传达】\n{message}"

            # 使用兼容性函数获取资产信息
            scene = self._get_compatible_data(data, "scene_designs", "scene_design")
            subject = self._get_compatible_data(data, "subject_designs", "subject_design")
            style = self._get_compatible_data(data, "style_designs", "style_design")

            # 提取分镜列表并转为 JSON 字符串
            storyboard_list = data.get("storyboard", [])
            shots_json = json.dumps(storyboard_list, ensure_ascii=False, indent=2)
            
            return (script_content, scene, subject, style, shots_json)

        except Exception as e:
            error_msg = f"Error: {str(e)}"
            logging.error(error_msg)
            return (error_msg, "N/A", "N/A", "N/A", "[]")

# 导出节点映射
NODE_CLASS_MAPPINGS = {
    "ScriptDisassembler": ScriptDisassembler
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ScriptDisassembler": "🎬 脚本拆解器"
}