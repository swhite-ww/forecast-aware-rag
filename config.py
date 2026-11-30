"""
全局配置
- DeepSeek API 完全兼容 OpenAI SDK, 只需改 base_url 和 api_key
- Embedding 模型走本地 sentence-transformers
"""
import os

# ============== LLM 配置 ==============
# 使用 DeepSeek API (OpenAI 兼容)
# 去 https://platform.deepseek.com 注册, 充 10 元, 拿到 API key
LLM_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "在这里填你的DeepSeek_API_Key")
LLM_BASE_URL = "https://api.deepseek.com"
LLM_MODEL = "deepseek-chat"   # DeepSeek-V3

# 如果你想改回 OpenAI, 只要改成:
# LLM_API_KEY = "sk-..."
# LLM_BASE_URL = "https://api.openai.com/v1"
# LLM_MODEL = "gpt-4o-mini"

# ============== Embedding 配置 ==============
# bge-small-zh-v1.5: 中文场景开源最优之一, 约 100MB, 首次运行会从 HuggingFace 下载
EMBEDDING_MODEL = "BAAI/bge-small-zh-v1.5"

# ============== 数据路径 ==============
DATA_DIR = "./data"
# 【R9 敏感性实验】三项可用环境变量覆盖, 默认值不变:
#   RAG_FORECAST_PATH / RAG_DOCS_PATH / RAG_CHROMA_DIR
# 用途: 让 02 / 03 / 04 指向 01 --noise-level 生成的污染预测与独立向量库,
#       不触碰 clean 的 forecasts.json 与 chroma_db。用法见 01_build_forecasts.py 头注释。
FORECAST_PATH = os.environ.get("RAG_FORECAST_PATH", f"{DATA_DIR}/forecasts.json")
DOCS_PATH = os.environ.get("RAG_DOCS_PATH", f"{DATA_DIR}/forecast_docs.json")
# 【R10】静态 KB 正式版 (150 条, 按 docs/KB构建手册_v2.md 建); 02 默认从此读取 (--kb v2)
STATIC_KB_V2_PATH = f"{DATA_DIR}/static_kb_v2.json"
# 02 实际入库的静态 KB 快照 (v2 或 --kb v1 回退的 12 条), 10/14 号脚本按此查 id→text
STATIC_KB_PATH = f"{DATA_DIR}/static_kb.json"
CHROMA_DIR = os.environ.get("RAG_CHROMA_DIR", f"{DATA_DIR}/chroma_db")
RESULTS_DIR = f"{DATA_DIR}/results"

# ============== 实验配置 ==============
TARGET_CITIES = ["桂林市", "北海市", "南宁市"]
TOP_K = 6   # 检索时取 top-k 文档。【R10 #7b②, 2026-09-16】5→6: B/B+ 总预算与 C 的 3+3 对齐, B+ n_final 自动联动; 决策与证据见 docs/MEMO_R10 第七节

# 假设"今天"是这个日期, 用于生成"未来预测"的叙事
ASSUMED_CURRENT_DATE = "2026-04-24"
