import os
from typing import List

import torch
import chromadb
import open_clip
from PIL import Image

from tagger import auto_tag_by_filename, infer_asset_type, generate_usage_suggestion


ASSET_DIR = "./data/assets"
CHROMA_DIR = "./vector_db/chroma"
COLLECTION_NAME = "game_assets"

SUPPORTED_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")


device = "cuda" if torch.cuda.is_available() else "cpu"

model, _, preprocess = open_clip.create_model_and_transforms(
    "ViT-B-32",
    pretrained="laion2b_s34b_b79k"
)

tokenizer = open_clip.get_tokenizer("ViT-B-32")

model = model.to(device)
model.eval()


client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_or_create_collection(name=COLLECTION_NAME)


def get_image_files(asset_dir: str = ASSET_DIR) -> List[str]:
    image_files = []

    if not os.path.exists(asset_dir):
        os.makedirs(asset_dir, exist_ok=True)
        return image_files

    for filename in os.listdir(asset_dir):
        if filename.lower().endswith(SUPPORTED_EXTENSIONS):
            image_files.append(os.path.join(asset_dir, filename))

    return image_files


def encode_image(image_path: str):
    """
    使用 CLIP 提取图片 embedding。
    """
    image = Image.open(image_path).convert("RGB")
    image_input = preprocess(image).unsqueeze(0).to(device)

    with torch.no_grad():
        image_features = model.encode_image(image_input)
        image_features = image_features / image_features.norm(dim=-1, keepdim=True)

    return image_features.cpu().numpy()[0]


def build_index(asset_dir: str = ASSET_DIR):
    """
    扫描素材文件夹，将图片向量写入 Chroma。
    """
    image_files = get_image_files(asset_dir)

    if not image_files:
        return {
            "success": False,
            "message": f"没有在 {asset_dir} 中找到图片素材。",
            "count": 0
        }

    added_count = 0

    for image_path in image_files:
        filename = os.path.basename(image_path)

        try:
            embedding = encode_image(image_path)

            tags = auto_tag_by_filename(filename)
            asset_type = infer_asset_type(filename)
            usage = generate_usage_suggestion(filename)

            collection.upsert(
                ids=[filename],
                embeddings=[embedding.tolist()],
                metadatas=[{
                    "filename": filename,
                    "path": image_path,
                    "tags": tags,
                    "asset_type": asset_type,
                    "usage": usage
                }],
                documents=[f"{filename} {tags} {asset_type} {usage}"]
            )

            added_count += 1
            print(f"[OK] 已入库：{filename}")

        except Exception as e:
            print(f"[ERROR] 处理失败：{filename}, 原因：{e}")

    return {
        "success": True,
        "message": f"向量库构建完成，共入库 {added_count} 张素材。",
        "count": added_count
    }


if __name__ == "__main__":
    result = build_index()
    print(result["message"])