
# 1. 导入模块
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# 2. 读取知识库
file_path = Path(__file__).parent / "knowledge" / "maintenance.txt"
text = file_path.read_text(encoding="utf-8")

# 3. 文本切分
splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20,
    separators=["\n\n", "\n", "。", "，", ""]
)

chunks = splitter.split_text(text)

print("文本片段数量：", len(chunks))

# 4. 加载本地Embedding模型
model_path = Path(__file__).parent / "models" / "bge-small-zh-v1.5"

embeddings = HuggingFaceEmbeddings(
    model_name=str(model_path),
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# 5. 文本向量化
vectors = embeddings.embed_documents(chunks)

# 6. 将文本与向量一一对应
text_embeddings = list(zip(chunks, vectors))

# 7. 建立FAISS向量索引
vectors_store = FAISS.from_embeddings(
    text_embeddings,
    embeddings
)

print("FAISS向量索引建立成功")

# 8. 定义知识检索函数
def search_knowledge(question: str) -> str:
    """根据用户问题检索工业设备运维知识。"""

    results = vectors_store.similarity_search(
        question,
        k=2
    )

    context = ""

    for doc in results:
        context += doc.page_content + "\n\n"

    return "资料来源：maintenance.txt\n" + context

# 9. 独立测试知识检索功能
if __name__ == "__main__":
    question = input("请输入知识检索问题：")
    print(search_knowledge(question))