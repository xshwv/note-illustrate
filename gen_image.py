#!/usr/bin/env python3
"""
笔记配图生成器 — 调用通义万相 DashScope API (异步模式)。
用法:
  python gen_image.py "你的prompt" --size 16:9 -o output.jpg
  python gen_image.py "政府三大职能框架，学术图表风格" -o 配图.jpg
"""

import os
import sys
import json
import time
import argparse
import requests
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
ENV_FILE = SCRIPT_DIR / ".env"

def load_env():
    env = {}
    if ENV_FILE.exists():
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    return env

env = load_env()
API_KEY = env.get("DASHSCOPE_API_KEY", os.environ.get("DASHSCOPE_API_KEY", ""))

SIZE_MAP = {
    "1:1": "1024*1024",
    "16:9": "1664*928",
    "9:16": "928*1664",
    "4:3": "1536*1152",
    "3:4": "1152*1536",
}


def generate(prompt: str, size: str = "1664*928", n: int = 1, output: str = None, model: str = "qwen-image-max"):
    """调用 DashScope 文生图 API (异步模式)"""

    url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": prompt}]
                }
            ]
        },
        "parameters": {
            "size": size,
            "n": n,
            "watermark": False,
        },
    }

    print(f"[模型] {model} | [尺寸] {size} | [提交中...]")

    # 1. 提交任务
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    data = resp.json()

    if resp.status_code != 200:
        print(f"[失败] {data.get('message', '未知错误')}")
        print(json.dumps(data, ensure_ascii=False, indent=2)[:500])
        return None

    # 同步模式：直接从 choices 获取结果
    choices = data.get("output", {}).get("choices", [])
    if not choices:
        print(f"[失败] 无返回结果: {json.dumps(data, ensure_ascii=False, indent=2)[:300]}")
        return None

    results = []
    for choice in choices:
        for content in choice.get("message", {}).get("content", []):
            if "image" in content:
                results.append(content["image"])
            elif "text" in content and content["text"].startswith("http"):
                results.append(content["text"])

    if not results:
        print(f"[失败] 没有图片 URL")
        return None

    # 下载图片
    saved = []
    for idx, img_url in enumerate(results):
        img_resp = requests.get(img_url, timeout=30)
        if img_resp.status_code != 200:
            print(f"  [下载失败 {idx+1}]")
            continue

        if output and n == 1:
            path = Path(output)
        elif output:
            stem, ext = os.path.splitext(output)
            path = Path(f"{stem}_{idx+1}{ext}")
        else:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = Path.cwd() / f"配图_{ts}_{idx+1}.jpg"

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            f.write(img_resp.content)
        print(f"[完成] {path} ({len(img_resp.content)//1024} KB)")
        saved.append(str(path))
    return saved


def main():
    parser = argparse.ArgumentParser(description="通义万相文生图 - 笔记配图生成器")
    parser.add_argument("prompt", nargs="+", help="图片描述")
    parser.add_argument("-m", "--model", default="qwen-image-max", help="模型名")
    parser.add_argument("-s", "--size", default="16:9", help="比例或尺寸")
    parser.add_argument("-n", "--num", type=int, default=1)
    parser.add_argument("-o", "--output", default=None)
    args = parser.parse_args()

    prompt = " ".join(args.prompt)
    size = SIZE_MAP.get(args.size, args.size)

    if not args.output:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = str(Path.cwd() / f"配图_{ts}.jpg")

    generate(prompt, size=size, n=args.num, output=args.output, model=args.model)


if __name__ == "__main__":
    main()
