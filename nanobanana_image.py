"""
调用 NanoBanana API 生成图片并保存到本地文件。
文档: https://docs.nanobananaapi.ai/
"""

import time
import requests

API_BASE = "https://api.nanobananaapi.ai"
API_KEY = "ABC"  # 请替换为真实 API Key


def generate_image(
    prompt: str,
    output_path: str = "nanobanana_output.jpg",
    *,
    image_size: str = "1:1",
    num_images: int = 1,
    poll_interval: float = 3.0,
    poll_timeout: float = 120.0,
) -> str:
    """
    根据文本描述生成图片并保存到文件。

    Args:
        prompt: 图片描述
        output_path: 保存路径
        image_size: 比例，如 "1:1", "16:9", "9:16"
        num_images: 生成张数 1–4
        poll_interval: 轮询间隔（秒）
        poll_timeout: 轮询超时（秒）

    Returns:
        保存后的本地文件路径

    Raises:
        RuntimeError: 提交失败、生成失败或超时
    """
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

    # 1. 提交生成任务（callBackUrl 为必填，用占位即可，本脚本用轮询取结果）
    resp = requests.post(
        f"{API_BASE}/api/v1/nanobanana/generate",
        headers=headers,
        json={
            "prompt": prompt,
            "type": "TEXTTOIAMGE",
            "numImages": num_images,
            "image_size": image_size,
            "callBackUrl": "https://example.com/callback",
        },
        timeout=30,
    )
    body = resp.json()
    if body.get("code") != 200:
        raise RuntimeError(f"提交任务失败: {body.get('msg', resp.text)}")

    task_id = body.get("data", {}).get("taskId")
    if not task_id:
        raise RuntimeError("响应中无 taskId")

    # 2. 轮询任务状态
    started = time.monotonic()
    while True:
        if time.monotonic() - started > poll_timeout:
            raise RuntimeError("等待生成超时")

        time.sleep(poll_interval)
        r = requests.get(
            f"{API_BASE}/api/v1/nanobanana/record-info",
            headers=headers,
            params={"taskId": task_id},
            timeout=15,
        )
        data = r.json()
        if data.get("code") != 200:
            continue
        d = data.get("data", {})
        success_flag = d.get("successFlag", -1)

        if success_flag == 1:
            # 成功：取 resultImageUrl 下载
            url = (d.get("response") or {}).get("resultImageUrl")
            if not url:
                raise RuntimeError("任务成功但无 resultImageUrl")
            break
        if success_flag in (2, 3):
            err = d.get("errorMessage") or d.get("msg", "生成失败")
            raise RuntimeError(f"生成失败: {err}")

    # 3. 下载并保存
    img_resp = requests.get(url, timeout=60)
    img_resp.raise_for_status()
    with open(output_path, "wb") as f:
        f.write(img_resp.content)
    return output_path


if __name__ == "__main__":
    import sys

    prompt = "A serene mountain landscape at sunset with a lake"
    out = "nanobanana_output.jpg"
    if len(sys.argv) >= 2:
        prompt = sys.argv[1]
    if len(sys.argv) >= 3:
        out = sys.argv[2]

    print("提示词:", prompt)
    print("保存路径:", out)
    try:
        path = generate_image(prompt, out)
        print("已保存:", path)
    except Exception as e:
        print("错误:", e)
        sys.exit(1)
