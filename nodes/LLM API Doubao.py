import os
import json
import torch
import base64
import numpy as np
from io import BytesIO
from PIL import Image
from openai import OpenAI, AuthenticationError
from server import PromptServer

class DoubaoLLMBase:
    def __init__(self):
        self.plugin_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
        self.key_file_path = os.path.join(self.plugin_dir, "api_key.json")

    def _get_or_save_key(self, service_name, input_key):
        config = {}
        if os.path.exists(self.key_file_path):
            try:
                with open(self.key_file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            except Exception: pass
        if input_key.strip():
            config[service_name] = input_key.strip()
            with open(self.key_file_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4)
            return input_key.strip()
        return config.get(service_name, "")

    def _clear_invalid_key(self, service_name):
        if os.path.exists(self.key_file_path):
            try:
                with open(self.key_file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                if service_name in config:
                    del config[service_name]
                    with open(self.key_file_path, 'w', encoding='utf-8') as f:
                        json.dump(config, f, indent=4)
            except Exception: pass

    def tensor_to_base64(self, tensor):
        img_np = (255. * tensor[0].cpu().numpy()).astype(np.uint8)
        pil_img = Image.fromarray(img_np)
        buffered = BytesIO()
        pil_img.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode("utf-8")

class DoubaoApiNode(DoubaoLLMBase):
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": ("STRING", {"default": "", "placeholder": "留空则使用保存的 doubao key"}),
                "base_url": ("STRING", {"default": "https://ark.cn-beijing.volces.com/api/v3"}),
                "model": ([
                    "doubao-seed-1-6-flash-250828",
                    "doubao-seed-1-8-251215",
                    "doubao-seed-code-preview-251028",
                    "doubao-seed-1-6-vision-250815"
                ], {"default": "doubao-seed-1-6-flash-250828"}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "system_instruction": ("STRING", {"multiline": True, "default": ""}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "max_tokens": ("STRING", {"default": "auto"}),
                "temperature": ("STRING", {"default": "auto"}),
                "top_p": ("STRING", {"default": "auto"}),
            },
            "optional": {
                "input_file_text": ("STRING", {"forceInput": True}),
                "images": ("IMAGE",),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text_response",)
    FUNCTION = "call_doubao"
    CATEGORY = "AI-Video"

    def call_doubao(self, api_key, base_url, model, prompt, system_instruction, seed, 
                    max_tokens, temperature, top_p, input_file_text=None, images=None):
        final_key = self._get_or_save_key("doubao", api_key)
        if not final_key:
            return ("错误：未检测到有效 API Key。",)

        final_user_prompt = prompt
        if input_file_text:
            final_user_prompt = f"{prompt}\n\n[附带文件内容]:\n{input_file_text}"

        try:
            client = OpenAI(api_key=final_key, base_url=base_url)
            user_content = [{"type": "text", "text": final_user_prompt}]
            if images is not None:
                user_content.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{self.tensor_to_base64(images)}"}})

            completion_params = {
                "model": model,
                "messages": [{"role": "system", "content": system_instruction}, {"role": "user", "content": user_content}],
                "stream": False,
                "seed": seed
            }

            # 处理自动参数
            try:
                if str(max_tokens).strip().lower() != "auto": completion_params["max_tokens"] = int(max_tokens)
            except: pass
            try:
                if str(temperature).strip().lower() != "auto": completion_params["temperature"] = float(temperature)
            except: pass
            try:
                if str(top_p).strip().lower() != "auto": completion_params["top_p"] = float(top_p)
            except: pass

            response = client.chat.completions.create(**completion_params)
            return (response.choices[0].message.content,)
        except AuthenticationError:
            self._clear_invalid_key("doubao")
            return ("豆包 API Key 验证失败。",)
        except Exception as e:
            return (f"豆包 API 调用出错: {str(e)}",)

NODE_CLASS_MAPPINGS = {"DoubaoApiNode": DoubaoApiNode}
NODE_DISPLAY_NAME_MAPPINGS = {"DoubaoApiNode": "LLM API doubao"}