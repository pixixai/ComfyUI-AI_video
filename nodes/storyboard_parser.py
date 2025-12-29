import json
import re

class StoryboardPromptParser:
    """
    分镜图提示词拆解器 (Storyboard Prompt Parser)
    功能：解析 JSON 数据，所有输出接口均返回“数组+对象”结构的 JSON 字符串。
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "json_input": ("STRING", {"multiline": True, "placeholder": "在此粘贴大模型生成的 JSON 字符串..."}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("style_prompt", "scene_prompt", "subject_prompt", "shots_prompt")
    FUNCTION = "parse_json"
    CATEGORY = "AI-Video"

    def _repair_json(self, json_str):
        """修复常见的 JSON 语法错误，特别针对字符串未闭合和丢失逗号的情况"""
        json_str = json_str.strip()
        json_str = re.sub(r'\}\s*\{', '}, {', json_str)
        json_str = re.sub(r'\]\s*\[', '], [', json_str)
        
        quotes_count = len(re.findall(r'(?<!\\)"', json_str))
        if quotes_count % 2 != 0:
            json_str += '"'
        
        open_braces = json_str.count('{') - json_str.count('}')
        open_brackets = json_str.count('[') - json_str.count(']')
        if open_braces > 0: json_str += '}' * open_braces
        if open_brackets > 0: json_str += ']' * open_brackets
        return json_str

    def _get_fuzzy_data(self, data, key_name, default_val=None):
        """模糊匹配键名，增强容错性"""
        variations = [
            key_name, 
            f"{key_name}s", 
            f"key_{key_name.replace('_prompt', '')}", 
            f"{key_name.replace('_prompt', '')}s", 
            key_name.replace('_prompt', '')
        ]
        for v in variations:
            if v in data: return data[v]
        return default_val

    def _ensure_list_of_dict(self, val, fallback_key="content"):
        """确保返回结果是 [{}, {}] 格式"""
        if val is None:
            return []
        if isinstance(val, list):
            # 如果是列表，确保里面是字典，如果不是则包装一下
            return [v if isinstance(v, dict) else {fallback_key: str(v)} for v in val]
        if isinstance(val, dict):
            # 如果是单对象，包装进列表
            return [val]
        # 如果是字符串或其他，包装进对象再进列表
        return [{fallback_key: str(val)}]

    def parse_json(self, json_input):
        try:
            # 提取 JSON 部分
            json_match = re.search(r'(\{.*\})', json_input, re.DOTALL)
            clean_input = json_match.group(1) if json_match else json_input.strip()

            try:
                data = json.loads(clean_input)
            except json.JSONDecodeError:
                data = json.loads(self._repair_json(clean_input))

            # 1. 风格提示词 (强制数组+对象)
            style_val = self._get_fuzzy_data(data, "style_prompt")
            style_prompt = json.dumps(self._ensure_list_of_dict(style_val), ensure_ascii=False)

            # 2. 场景提示词 (强制数组+对象)
            scene_val = self._get_fuzzy_data(data, "scene_prompt")
            scene_prompt = json.dumps(self._ensure_list_of_dict(scene_val), ensure_ascii=False)

            # 3. 主体提示词 (强制数组+对象)
            subject_val = self._get_fuzzy_data(data, "subject_prompt")
            subject_prompt = json.dumps(self._ensure_list_of_dict(subject_val), ensure_ascii=False)

            # 4. 分镜提示词 (整体输出，强制数组+对象)
            shots_val = self._get_fuzzy_data(data, "shots_prompt")
            shots_prompt = json.dumps(self._ensure_list_of_dict(shots_val, fallback_key="prompt"), ensure_ascii=False)
            
            return (style_prompt, scene_prompt, subject_prompt, shots_prompt)
            
        except Exception as e:
            err = json.dumps([{"error": str(e)}], ensure_ascii=False)
            return (err, err, err, err)

# 注册
NODE_CLASS_MAPPINGS = {"StoryboardPromptParser": StoryboardPromptParser}
NODE_DISPLAY_NAME_MAPPINGS = {"StoryboardPromptParser": "分镜图提示词拆解器"}