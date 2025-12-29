import os
import json
import torch
from openai import OpenAI, AuthenticationError
from server import PromptServer

class DeepSeekApiNode:
    """
    DeepSeek API 专用节点。
    支持自动参数模式：当 max_tokens/temperature/top_p 为 'auto' 时使用服务端配置。
    """
    def __init__(self):
        self.plugin_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
        self.key_file_path = os.path.join(self.plugin_dir, "api_key.json")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": ("STRING", {"default": "", "placeholder": "留空则尝试使用已保存的 Key"}),
                "base_url": ("STRING", {"default": "https://api.deepseek.com"}),
                "model": (["deepseek-chat", "deepseek-reasoner"], {"default": "deepseek-chat"}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "system_instruction": ("STRING", {"multiline": True, "default": ""}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "max_tokens": ("STRING", {"default": "auto"}),
                "temperature": ("STRING", {"default": "auto"}),
                "top_p": ("STRING", {"default": "auto"}),
            },
            "optional": {
                "input_file_text": ("STRING", {"forceInput": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text_response",)
    FUNCTION = "call_deepseek"
    CATEGORY = "AI-Video"

    def _get_or_save_key(self, input_key):
        config = {}
        if os.path.exists(self.key_file_path):
            try:
                with open(self.key_file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            except Exception: pass

        if input_key.strip():
            config["deepseek"] = input_key.strip()
            with open(self.key_file_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4)
            return input_key.strip()
        
        return config.get("deepseek", "")

    def _clear_invalid_key(self):
        if os.path.exists(self.key_file_path):
            try:
                with open(self.key_file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                if "deepseek" in config:
                    del config["deepseek"]
                    with open(self.key_file_path, 'w', encoding='utf-8') as f:
                        json.dump(config, f, indent=4)
            except Exception: pass

    def call_deepseek(self, api_key, base_url, model, prompt, system_instruction, seed, 
                      max_tokens, temperature, top_p, input_file_text=None):
        final_key = self._get_or_save_key(api_key)
        if not final_key:
            return ("错误：未检测到有效 API Key。",)

        final_user_prompt = prompt
        if input_file_text:
            final_user_prompt = f"{prompt}\n\n[附带文件内容]:\n{input_file_text}"

        try:
            client = OpenAI(api_key=final_key, base_url=base_url)

            completion_params = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": final_user_prompt},
                ],
                "stream": False,
                "seed": seed
            }

            # 自动模式逻辑处理
            try:
                if str(max_tokens).strip().lower() != "auto":
                    completion_params["max_tokens"] = int(max_tokens)
            except: pass
            try:
                if str(temperature).strip().lower() != "auto":
                    completion_params["temperature"] = float(temperature)
            except: pass
            try:
                if str(top_p).strip().lower() != "auto":
                    completion_params["top_p"] = float(top_p)
            except: pass

            response = client.chat.completions.create(**completion_params)
            result = response.choices[0].message.content
            
            PromptServer.instance.send_sync("llm_node_status", {"status": "success", "node": "DeepSeekApiNode"})
            return (result,)

        except AuthenticationError:
            self._clear_invalid_key()
            return ("API Key 验证失败，已自动清除本地保存的 Key。",)
        except Exception as e:
            return (f"DeepSeek API 调用出错: {str(e)}",)

    @classmethod
    def IS_CHANGED(cls, prompt, api_key, model, system_instruction, seed, max_tokens, temperature, top_p, **kwargs):
        import hashlib
        m = hashlib.sha256()
        for v in [prompt, api_key, model, system_instruction, seed, max_tokens, temperature, top_p]:
            m.update(str(v).encode("utf-8"))
        return m.digest().hex()

NODE_CLASS_MAPPINGS = {"DeepSeekApiNode": DeepSeekApiNode}
NODE_DISPLAY_NAME_MAPPINGS = {"DeepSeekApiNode": "LLM API DeepSeek"}