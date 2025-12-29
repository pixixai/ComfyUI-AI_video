import json

class JSONArraySelector:
    """
    JSON 数组选择器节点
    功能：根据模式、索引和长度从 JSON 数组中提取子集
    """
    
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "json_data": ("STRING", {"multiline": True, "forceInput": True}),
                "mode": (["chunk", "slice"], {"default": "chunk"}),
                "index": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff, "step": 1}),
                "length": ("INT", {"default": 1, "min": 1, "max": 0xffffffffffffffff, "step": 1}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("storyboard_prompt",)
    FUNCTION = "select_elements"
    CATEGORY = "AI-Video"

    def select_elements(self, json_data, mode, index, length):
        try:
            # 1. 解析 JSON
            data = json.loads(json_data)
            
            # 2. 验证是否为数组/列表
            if not isinstance(data, list):
                print(f"⚠️ JSONArraySelector 警告: 输入内容不是 JSON 数组。")
                return ("[]",)
            
            # 3. 根据模式计算起止索引
            if mode == "slice":
                # 切片模式：直接从 index 开始取 length 个
                start_idx = index
                end_idx = index + length
            else:
                # 分块模式 (Chunk)：将 index 视为块序号
                # 索引 0: 0 -> length
                # 索引 1: length -> 2*length
                start_idx = index * length
                end_idx = (index + 1) * length
            
            # 4. 执行截取
            selected_items = data[start_idx : end_idx]
            
            # 5. 序列化输出
            result_json = json.dumps(selected_items, ensure_ascii=False, indent=2)
            
            return (result_json,)

        except json.JSONDecodeError as e:
            print(f"❌ JSONArraySelector 错误: JSON 解析失败 - {str(e)}")
            return ("[]",)
        except Exception as e:
            print(f"❌ JSONArraySelector 发生未知错误: {str(e)}")
            return ("[]",)

# 导出节点映射
NODE_CLASS_MAPPINGS = {
    "JSONArraySelector": JSONArraySelector
}

# 导出节点显示名称
NODE_DISPLAY_NAME_MAPPINGS = {
    "JSONArraySelector": "JSON数组选择器"
}