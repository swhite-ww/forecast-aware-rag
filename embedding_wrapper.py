"""
embedding_wrapper.py
=====================
Embedding 模型的统一入口, 带容错:
- 优先加载 BAAI/bge-small-zh-v1.5 (论文正式用)
- 如果下载失败(沙盒/离线环境), 降级到 hash-based 伪 embedding 用于 pipeline 测试

这个容错设计只影响开发测试阶段, 论文实验阶段必须用真实 embedding。
"""
import hashlib
import numpy as np
from config import EMBEDDING_MODEL


class HashEmbedding:
    """
    基于字符 hash 的伪 embedding, 仅用于开发阶段 pipeline 验证。
    有基本的"语义"感知能力(相同词会产生相似向量), 但不如真模型。
    论文实验必须用真实 embedding 替换。
    """
    def __init__(self, dim=384):
        self.dim = dim

    def _text_to_vec(self, text):
        # 用 2-gram 做局部 hash, 对每个gram的hash值在384维空间打散
        vec = np.zeros(self.dim, dtype=np.float32)
        text = text.lower().replace(" ", "")
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            h = int(hashlib.md5(bigram.encode()).hexdigest(), 16)
            idx = h % self.dim
            vec[idx] += 1.0
        # L2 normalize
        n = np.linalg.norm(vec)
        if n > 0:
            vec /= n
        return vec

    def encode(self, texts, normalize_embeddings=True, **kwargs):
        if isinstance(texts, str):
            texts = [texts]
        return np.stack([self._text_to_vec(t) for t in texts])


def load_embedder():
    """
    尝试加载 bge-small-zh, 失败则返回 HashEmbedding。
    返回一个有 .encode() 方法的对象。
    """
    try:
        from sentence_transformers import SentenceTransformer
        print(f"[embedder] 尝试加载 {EMBEDDING_MODEL} ...")
        model = SentenceTransformer(EMBEDDING_MODEL)
        print(f"[embedder] OK: 使用真实 bge-small-zh (dim={model.get_sentence_embedding_dimension()})")
        return model, "bge-small-zh"
    except Exception as e:
        print(f"[embedder] 加载失败 ({type(e).__name__}), 降级到 HashEmbedding")
        print(f"[embedder] 提示: 论文实验必须用真实模型, 本次降级仅用于 pipeline 测试")
        return HashEmbedding(dim=384), "hash-fallback"
