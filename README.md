# GameAsset-CLIP-RAG

基于 CLIP + Chroma + Streamlit 的多模态游戏素材语义检索与自动打标系统。

## 项目简介

本项目面向游戏素材管理场景，验证“自然语言描述 → 游戏素材图片召回 → 自动标签生成 → 可视化展示”的完整流程。

系统使用 CLIP 分别提取图片和文本的跨模态语义特征，将游戏素材图片 embedding 存入 Chroma 向量数据库。用户输入自然语言描述，例如“红色火焰风格的武器”“森林场景”“冰系魔法特效”，系统可以返回语义相似的素材图片，并展示自动标签、素材类型和推荐用途。

## 技术栈

- Python
- Streamlit
- CLIP / open_clip
- Chroma
- PyTorch
- Pillow

## 项目功能

- 游戏素材图片批量导入
- CLIP 图片向量提取
- Chroma 向量持久化存储
- 自然语言跨模态检索
- Top-K 相似素材召回
- 基于文件名规则的自动打标
- 素材类型识别
- 推荐用途生成
- Streamlit 可视化展示

## 项目结构

```text
GameAsset-CLIP-RAG/
├── app.py
├── build_index.py
├── search.py
├── tagger.py
├── requirements.txt
├── README.md
├── data/
│   └── assets/
└── vector_db/