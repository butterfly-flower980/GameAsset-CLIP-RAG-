import torch
import chromadb
import open_clip


CHROMA_DIR = "./vector_db/chroma"
COLLECTION_NAME = "game_assets"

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


def encode_text(text: str):
    """
    使用 CLIP 提取文本 embedding。
    """
    text_tokens = tokenizer([text]).to(device)

    with torch.no_grad():
        text_features = model.encode_text(text_tokens)
        text_features = text_features / text_features.norm(dim=-1, keepdim=True)

    return text_features.cpu().numpy()[0]


def search_assets(query: str, top_k: int = 5, asset_type: str = "全部"):
    """
    根据自然语言描述检索相似游戏素材。
    """
    query_embedding = encode_text(query)

    where_filter = None

    if asset_type != "全部":
        where_filter = {
            "asset_type": asset_type
        }

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k,
        where=where_filter
    )

    return results


def get_collection_count() -> int:
    """
    获取当前向量库中的素材数量。
    """
    try:
        return collection.count()
    except Exception:
        return 0