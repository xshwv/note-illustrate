---
name: note-illustrate
description: 调用通义万相生成配图，保存到笔记库 8_附件/。触发词："画张图"、"生成配图"、"帮我配张图"、"画个图"、"文生图"、"生成一张图"、"给这篇笔记配图"、"画一张"、"配图"。
---

# 文生图 Skill

调用通义万相 Qwen-Image-Max 生成配图，用于笔记插图、课堂讲义、学术图表。

## 工具

脚本路径：`~/.claude/skills/note-illustrate/gen_image.py`
API 密钥：`~/.claude/skills/note-illustrate/.env`（与 Skill 同目录，脚本自动读取）

## 工作流

### 第一步：理解需求

从对话中提取：
- **图片内容**：用户想画什么？如果描述不清晰，追问补充细节（主体、场景、风格、色彩）
- **用途**：笔记配图 / 课堂讲义 / 学术图表 / 海报 等
- **尺寸**：默认 16:9（适合讲义），用户可指定 1:1 / 9:16 / 4:3

如果用户只说"给这篇配图"但没说什么内容，**先读当前打开的笔记，根据笔记主题构造 prompt**。

### 第二步：构造 prompt（关键环节）

> **目标效果**：追求类似 Google Gemini 文生图的质感——色彩生动、光影自然、画面有"松弛感"而非 AI 感。Prompt 质量决定了 80% 的成图效果。

#### 不同场景的 prompt 模板

**学术笔记 / 学生草稿风格：**
```
A hand-drawn student notebook sketch on [主题]. Style: blue ballpoint pen on white paper with faint ruled lines, handwritten labels, organic and slightly imperfect lines. Different colors for different elements — students use colored pens and highlighters. Lively and visual, textbook margin note aesthetic. Clean white background.
```
关键词：hand-drawn, notebook sketch, handwritten labels, ballpoint pen, ruled paper, organic lines, colorful, student doodle

**学术图表 / 框架图：**
```
A clean academic infographic showing [主题]. White background, dark blue primary color with orange/red accent colors. Professional information graphic layout, clear hierarchical structure. Minimalist design, no unnecessary decoration.
```
关键词：academic infographic, clean layout, hierarchical, professional, white background, dark blue accent

**课堂讲义配图：**
```
Textbook illustration style showing [主题]. Simple and clear line drawing, educational diagram, labeled components, suitable for lecture slides. Light color palette, high contrast for projection.
```
关键词：textbook illustration, educational diagram, labeled, lecture slide, high contrast

**概念示意图：**
```
A conceptual illustration explaining [主题]. Visual metaphor style, warm and natural colors, soft lighting, magazine editorial quality. Professional but approachable.
```
关键词：conceptual illustration, visual metaphor, editorial quality, natural lighting, warm tones

#### 通用原则

- **英文 prompt 效果优于中文**（模型训练语料以英文为主），但中文标注内容用中文写
- **不要堆砌矛盾风格**，"高清 4K 大师作品"这类空泛词去掉——反而降低质量
- **风格关键词比技术参数重要**，"hand-drawn"、"textbook style"、"editorial quality" 比分辨率数字有效
- **指定色彩方案**：不同元素用不同颜色区分，增加生动度
- **增加画面叙事**：不只是"一张柱状图"，而是"学生笔记本上用彩色笔画的对比图"

### 第三步：生成

```bash
PYTHONIOENCODING=utf-8 python ~/.claude/skills/note-illustrate/gen_image.py "[prompt]" -s "[size]" -o "[output-path].jpg"
```

参数说明：
- `-s`：尺寸，默认 16:9。选项：1:1 / 16:9 / 9:16 / 4:3
- `-o`：输出路径（必填）。如在 vault 内则存到 `8_附件/`，在其他项目则存到当前工作目录
- `-m`：模型，默认 qwen-image-max

### 第四步：插入笔记

生成后：
1. 告诉用户文件路径和大小
2. 询问是否插入到当前笔记
3. 如果插入，使用相对路径：`![[../8_附件/filename.jpg]]`（从笔记所在文件夹引用）

## 模型能力说明

| 擅长 | 不擅长 |
|------|--------|
| 学术图表、信息图 | 照片级写实人像 |
| 中文文字渲染（短词/词组） | 复杂手指细节 |
| 概念插画、流程图可视化 | 长句中文标注（>15字） |
| 课堂讲义配图 | 精确数据图表 |
| 手绘风格、笔记本风格 | — |

## 关于效果

当前使用 Qwen-Image-Max 模型。生成效果对标 Google Gemini 文生图的方向——追求色彩自然、画面生动、减少 AI 感。Prompt 构造是核心环节，同样的模型，好的 prompt 和差的 prompt 是天壤之别。

## 示例

用户："帮我画张图，政府三大职能的框架图"

→ 构造英文 prompt（学术图表风格）→ 16:9 → 生成 → 保存到 `8_附件/政府三大职能.jpg` → 询问插入
