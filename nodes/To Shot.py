class ToShot:
    """
    将文本和数值封装为单个分镜对象 (Dictionary)
    """
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "framing": ("STRING", {"default": "景别、构图描述...", "multiline": True}),
                "content": ("STRING", {"default": "画面内容描述...", "multiline": True}),
                "audio": ("STRING", {"default": "音效、对白、旁白描述...", "multiline": True}),
                "duration": ("INT", {"default": 3, "min": 1, "max": 60}),
            }
        }

    RETURN_TYPES = ("SHOT",)
    RETURN_NAMES = ("shot",)
    FUNCTION = "execute"
    CATEGORY = "AI-Video"

    def execute(self, framing, content, audio, duration):
        # 封装为字典，供合并节点使用
        shot = {
            "framing": framing,
            "content": content,
            "audio": audio,
            "duration": duration
        }
        return (shot,)

NODE_CLASS_MAPPINGS = {
    "ToShot": ToShot
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ToShot": "🎬 To Shot"
}