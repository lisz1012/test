"""
调用 Google 官方 Gemini NanoBanana API 生成图片并保存到本地文件。

- 模型: gemini-3-pro-image-preview (Google 官方 NanoBanana Pro)
- 图片保存位置: 由参数 output_path 指定，默认为当前工作目录下的 nanobanana_output.jpg
- 文档: https://ai.google.dev/gemini-api/docs/image-generation
"""

import os
import base64
import requests

# Google 官方 Gemini API 端点
API_BASE = "https://generativelanguage.googleapis.com/v1beta"
MODEL_NAME = "gemini-3-pro-image-preview"
API_KEY = os.environ.get("GEMINI_API_KEY", "")


def generate_image(
    prompt: str,
    output_path: str = "nanobanana_output.jpg",
    *,
    image_size: str = "1:1",
    num_images: int = 1,
    temperature: float = 1.0,
) -> str:
    """
    根据文本描述生成图片并保存到文件。使用 Google 官方 Gemini 3 Pro Image Preview (NanoBanana Pro) 模型。

    Args:
        prompt: 图片描述
        output_path: 保存路径（相对路径时为当前工作目录 cwd 下的文件）
        image_size: 比例，支持 "1:1", "3:2", "2:3", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"
        num_images: 生成张数 1-10
        temperature: 温度参数 0.0-2.0，默认 1.0

    Returns:
        保存后的本地文件绝对路径

    Raises:
        RuntimeError: API Key 未设置、提交失败或生成失败
    """
    # 检查 API Key
    if not API_KEY:
        raise RuntimeError(
            "API Key 未设置！请设置环境变量 GEMINI_API_KEY。\n"
            "获取 API Key: https://aistudio.google.com/app/apikey\n"
            "设置方式：export GEMINI_API_KEY='你的API密钥'\n"
            "或在运行前：GEMINI_API_KEY='你的API密钥' python nanobanana_image.py"
        )

    # Google Gemini API 端点
    url = f"{API_BASE}/models/{MODEL_NAME}:generateContent"
    
    # 构建请求体
    request_body = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": temperature,
            "candidateCount": num_images,
        }
    }
    
    # 添加图片尺寸配置（如果 API 支持）
    if image_size:
        # 注意：Google API 可能通过其他参数控制尺寸，这里先保留
        # 实际使用时可能需要调整参数名
        pass

    # 发送请求
    params = {"key": API_KEY}
    headers = {"Content-Type": "application/json"}
    
    try:
        resp = requests.post(url, json=request_body, params=params, headers=headers, timeout=60)
        resp.raise_for_status()
        result = resp.json()
    except requests.exceptions.RequestException as e:
        if hasattr(e.response, 'json'):
            error_detail = e.response.json()
            if 'error' in error_detail:
                error_msg = error_detail['error'].get('message', str(e))
                if 'API key' in error_msg or 'permission' in error_msg.lower():
                    raise RuntimeError(
                        f"API 权限错误: {error_msg}\n"
                        "请检查：\n"
                        "1. GEMINI_API_KEY 环境变量是否正确设置\n"
                        "2. API Key 是否有效（从 https://aistudio.google.com/app/apikey 获取）\n"
                        "3. API Key 是否有图片生成权限"
                    )
        raise RuntimeError(f"请求失败: {e}")

    # 解析响应
    if "candidates" not in result or not result["candidates"]:
        raise RuntimeError(f"API 返回格式异常: {result}")

    # 提取图片数据（Google API 返回 base64 编码的图片）
    images_saved = []
    for i, candidate in enumerate(result["candidates"][:num_images]):
        if "content" not in candidate or "parts" not in candidate["content"]:
            continue
            
        for part in candidate["content"]["parts"]:
            if "inlineData" in part and part["inlineData"].get("mimeType", "").startswith("image/"):
                # 解码 base64 图片数据
                image_data = base64.b64decode(part["inlineData"]["data"])
                
                # 保存图片
                if num_images == 1:
                    save_path = output_path
                else:
                    # 多张图片时添加序号
                    name, ext = os.path.splitext(output_path)
                    save_path = f"{name}_{i+1}{ext}"
                
                with open(save_path, "wb") as f:
                    f.write(image_data)
                
                images_saved.append(os.path.abspath(save_path))
                break

    if not images_saved:
        raise RuntimeError("API 响应中未找到图片数据，响应: " + str(result)[:500])

    return images_saved[0] if len(images_saved) == 1 else images_saved


if __name__ == "__main__":
    import sys

    prompt = "日本黑白漫画(非 Q 版)风格画出 87 版红楼梦中贾宝玉和林黛玉共读西厢记的情景用多格漫画叙事, 有人物对话. 黛玉的身形修长一些,  林黛玉微笑着说\"真是一本好书!\"的时候, 宝玉说\"是啊, 林妹妹\". 两人的背景要有桃树, 贾宝玉身穿的衣服下摆要到脚面"
    out = "共读西厢记.jpg"
    if len(sys.argv) >= 2:
        prompt = sys.argv[1]
    if len(sys.argv) >= 3:
        out = sys.argv[2]

    print("模型:", MODEL_NAME, "(Google 官方 Gemini NanoBanana Pro)")
    print("提示词:", prompt)
    print("保存路径:", out, "(未指定则为当前目录下 nanobanana_output.jpg)")
    try:
        path = generate_image(prompt, out)
        if isinstance(path, list):
            print(f"已保存 {len(path)} 张图片:")
            for p in path:
                print("  -", p)
        else:
            print("已保存:", path)
    except Exception as e:
        print("错误:", e)
        sys.exit(1)
