import torch

class ToImageBatch:
    """
    动态接收多个图像输入，并将它们组合为一个图像批次 (Batch)
    """
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {},
            "optional": {
                # 默认提供第一个插槽，后续由 JS 动态增加
                "image_1": ("IMAGE",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "execute"
    CATEGORY = "AI-Video"

    def execute(self, **kwargs):
        images = []
        
        # 获取所有以 image_ 开头的输入并排序
        image_keys = [k for k in kwargs.keys() if k.startswith("image_")]
        # 按照数字序号排序，确保 image_1, image_2, ... 的顺序
        sorted_keys = sorted(image_keys, key=lambda x: int(x.split('_')[1]))
        
        for key in sorted_keys:
            img = kwargs[key]
            if img is not None:
                images.append(img)
        
        if len(images) == 0:
            # 如果没有输入，返回一个 1x64x64 的黑色像素占位图像
            return (torch.zeros([1, 64, 64, 3]),)
            
        # 使用 torch.cat 在批次维度 (dim 0) 进行合并
        # 注意：合并的图像必须具有相同的宽高分辨率
        combined_image = torch.cat(images, dim=0)
        
        return (combined_image,)

NODE_CLASS_MAPPINGS = {
    "ToImageBatch": ToImageBatch
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ToImageBatch": "🖼️ To ImageBatch"
}