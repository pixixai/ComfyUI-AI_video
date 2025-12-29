import json

class JSONPreviewer:
    """
    JSON预览器 (JSON Previewer):
    专门用于预览结构化 JSON 数组中的文字对象。
    支持自定义默认列数、动态网格布局和内容自动排版。
    兼容纯文本数组和对象数组。
    """
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "json_input": ("STRING", {"forceInput": True}),
                "columns": ("INT", {"default": 4, "min": 1, "max": 12, "step": 1}),
            }
        }

    RETURN_TYPES = ()
    FUNCTION = "preview_json"
    OUTPUT_NODE = True
    CATEGORY = "AI-Video"

    def preview_json(self, json_input, columns):
        # 安全解析 JSON
        try:
            data = json.loads(json_input)
        except Exception as e:
            # 解析失败，把错误信息包装成对象
            data = [{"error": f"JSON解析失败: {str(e)}"}]

        # 数据标准化处理：确保传给前端的 list 中每个元素都是 dict
        # 这样前端的 Object.entries 逻辑就不用改了
        formatted_data = []
        
        if isinstance(data, list):
            for i, item in enumerate(data):
                if isinstance(item, dict):
                    # 如果本来就是对象，直接用
                    formatted_data.append(item)
                else:
                    # 如果是字符串、数字等，包装成字典
                    # 使用 'value' 或 'content' 作为键名
                    # 如果有索引需求，也可以加上 index
                    formatted_data.append({
                        "index": i + 1,
                        "content": str(item)
                    })
        elif isinstance(data, dict):
            # 如果输入是单个对象，直接放入列表
            formatted_data = [data]
        else:
            # 如果是纯字符串或其他类型
            formatted_data = [{"content": str(data)}]

        # 将数据和列数发送给前端 UI
        return {"ui": {"json_data": formatted_data, "columns": [columns]}}

# 注册节点
NODE_CLASS_MAPPINGS = {
    "JSONPreviewer": JSONPreviewer
}

# 导出显示名称
NODE_DISPLAY_NAME_MAPPINGS = {
    "JSONPreviewer": "📋 JSON 文本预览器"
}