import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


# 加载本地环境变量
load_dotenv(Path(__file__).parent / ".env")


# 创建DeepSeek大模型
def get_model():

    return ChatOpenAI(
        model=os.environ["AI_MODEL"].strip(),
        api_key=os.environ["AI_API_KEY"].strip(),
        base_url=os.environ["AI_BASE_URL"].strip(),
        temperature=0,
        extra_body={
            "thinking": {
                "type": "disabled"
            }
        }
    )


# 测试大模型
if __name__ == "__main__":

    model = get_model()

    response = model.invoke("请解释什么是RAG")

    print(response.content)