import os

import streamlit as st
from PIL import Image

from build_index import build_index
from search import search_assets, get_collection_count

st.set_page_config(
    page_title="GameAsset-CLIP-RAG",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 GameAsset-CLIP-RAG")
st.caption("基于 CLIP + Chroma 的多模态游戏素材语义检索与自动打标系统")

with st.sidebar:
    st.header("系统控制台")

    asset_count = get_collection_count()
    st.metric("当前素材库数量", asset_count)

    if st.button("构建 / 更新素材向量库"):
        with st.spinner("正在提取图片向量并写入 Chroma，请稍等..."):
            result = build_index()

        if result["success"]:
            st.success(result["message"])
        else:
            st.warning(result["message"])

    st.divider()

    st.markdown("### 使用说明")
    st.markdown(
        """
        1. 将游戏素材图片放入 `data/assets/`
        2. 点击“构建 / 更新素材向量库”
        3. 输入自然语言描述进行检索

        示例查询：
        - 红色火焰风格的武器
        - 森林场景
        - 蓝色冰系魔法特效
        - 科幻机器人角色
        """
    )

st.subheader("自然语言检索")

query = st.text_input(
    "请输入你想搜索的游戏素材描述：",
    value="红色火焰风格的武器"
)

col_a, col_b = st.columns([1, 1])

with col_a:
    top_k = st.slider("返回结果数量", min_value=1, max_value=10, value=5)

with col_b:
    asset_type = st.selectbox(
        "素材类型过滤",
        ["全部", "角色", "武器", "场景", "特效", "道具", "其他"]
    )

if st.button("开始搜索", type="primary"):
    if not query.strip():
        st.warning("请输入搜索内容。")
    else:
        with st.spinner("正在进行跨模态语义检索..."):
            results = search_assets(query=query, top_k=top_k, asset_type=asset_type)

        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        if not ids:
            st.warning("没有找到相关素材，请尝试更换关键词或先构建向量库。")
        else:
            st.success(f"找到 {len(ids)} 个相关素材")

            for rank, (asset_id, distance, meta) in enumerate(
                    zip(ids, distances, metadatas),
                    start=1
            ):
                st.divider()

                col1, col2 = st.columns([1, 2])

                with col1:
                    image_path = meta.get("path", "")

                    if os.path.exists(image_path):
                        image = Image.open(image_path).convert("RGB")
                        st.image(image, caption=f"Top {rank}: {asset_id}", use_container_width=True)
                    else:
                        st.warning("图片文件不存在，可能已被移动。")

                with col2:
                    st.markdown(f"### Top {rank}: {asset_id}")

                    similarity_score = 1 - distance
                    st.write(f"**相似度得分：** {similarity_score:.4f}")
                    st.write(f"**素材类型：** {meta.get('asset_type', '未知')}")
                    st.write(f"**自动标签：** {meta.get('tags', '无')}")
                    st.write(f"**推荐用途：** {meta.get('usage', '暂无推荐')}")

                    with st.expander("查看素材元信息"):
                        st.json(meta)

st.divider()

st.markdown(
    """
    ### 项目说明

    本项目面向游戏素材管理场景，使用 CLIP 对图片和文本进行统一语义编码，
    通过 Chroma 向量数据库实现自然语言到游戏素材图片的跨模态检索，
    并结合自动打标与用途推荐能力，辅助游戏资产的语义化管理和内容推荐。
    """
)