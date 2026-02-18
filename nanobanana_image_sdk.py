"""
使用 Google 官方 GenAI SDK 调用 Gemini NanoBanana API（备选方案）。

需要安装: pip install google-genai

- 模型: gemini-2.5-flash-image (Google 官方)
- 文档: https://ai.google.dev/gemini-api/docs/image-generation
"""

import os
from google import genai

MODEL_NAME = "gemini-2.5-flash-image"
API_KEY = os.environ.get("GEMINI_API_KEY", "")


def generate_image(
    prompt: str,
    output_path: str = "nanobanana_output.jpg",
    *,
    num_images: int = 1,
    temperature: float = 1.0,
) -> str:
    """
    使用 Google 官方 SDK 生成图片。

    Args:
        prompt: 图片描述
        output_path: 保存路径
        num_images: 生成张数 1-10
        temperature: 温度参数 0.0-2.0

    Returns:
        保存后的本地文件绝对路径
    """
    if not API_KEY:
        raise RuntimeError(
            "API Key 未设置！请设置环境变量 GEMINI_API_KEY。\n"
            "获取 API Key: https://aistudio.google.com/app/apikey"
        )

    # 初始化客户端
    client = genai.Client(api_key=API_KEY)
    
    # 生成图片
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[prompt],
        config={
            "temperature": temperature,
            "candidate_count": num_images,
        }
    )
    
    # 保存图片
    images_saved = []
    for i, candidate in enumerate(response.candidates[:num_images]):
        for part in candidate.content.parts:
            if hasattr(part, 'inline_data') and part.inline_data:
                image_data = part.inline_data.data
                
                if num_images == 1:
                    save_path = output_path
                else:
                    name, ext = os.path.splitext(output_path)
                    save_path = f"{name}_{i+1}{ext}"
                
                with open(save_path, "wb") as f:
                    f.write(image_data)
                
                images_saved.append(os.path.abspath(save_path))
    
    if not images_saved:
        raise RuntimeError("未生成图片")
    
    return images_saved[0] if len(images_saved) == 1 else images_saved


if __name__ == "__main__":
    import sys
    
    prompt = sys.argv[1] if len(sys.argv) >= 2 else "A serene mountain landscape"
    out = sys.argv[2] if len(sys.argv) >= 3 else "nanobanana_output.jpg"
    
    print("模型:", MODEL_NAME, "(Google 官方 SDK)")
    print("提示词:", prompt)
    try:
        path = generate_image(prompt, out)
        print("已保存:", path)
    except Exception as e:
        print("错误:", e)
        sys.exit(1)
