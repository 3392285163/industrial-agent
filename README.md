
# 工业设备智能运维助手
Industrial Equipment Maintenance Agent

## 1. 项目简介

本项目是一个基于大语言模型（LLM）、Agent 和检索增强生成（RAG）
技术的工业设备智能运维辅助系统。

系统结合工业设备模拟运行数据和本地运维知识库，实现设备状态查询、
温度异常检测、能耗计算、故障原因分析及智能运维问答。

通过自然语言交互，用户可以查询设备信息，并获取结合知识库的
辅助分析与维护建议。

目前项目使用模拟设备数据，主要用于工业智能运维场景的技术验证。

## 2. 核心功能

- 设备运行状态查询
- 设备温度异常检测
- 设备耗电量自动计算
- 本地工业运维知识库检索
- 基于 RAG 的故障原因分析
- Agent 多工具协同调用
- 多轮对话与上下文管理
- 工具调用过程展示
- 工业设备运行数据可视化
- Streamlit Web 交互界面

## 3. 技术栈

| 技术 | 主要用途 |
| --- | --- |
| Python | 系统开发 |
| DeepSeek | 大语言模型推理 |
| LangChain | Agent 与工具调用 |
| BGE-small-zh-v1.5 | 中文文本向量化 |
| Sentence Transformers | 本地 Embedding |
| FAISS | 向量存储与相似度检索 |
| RAG | 检索增强生成 |
| Pandas | 设备数据处理 |
| Streamlit | Web 界面与数据可视化 |
| python-dotenv | 环境变量与 API 配置管理 |

## 4. 系统架构

```mermaid
flowchart TD
    A[用户自然语言提问] --> B[Streamlit Web界面]
    B --> C[Agent智能体]
    C <--> D[DeepSeek大语言模型]
    C --> E[设备状态查询工具]
    C --> F[温度异常检测工具]
    C --> G[能耗计算工具]
    C --> H[知识库检索工具]
    H --> I[BGE文本向量化]
    I --> J[FAISS向量检索]
    K[工业设备运维手册] --> J
    E --> L[工具执行结果]
    F --> L
    G --> L
    J --> L
    L --> C
    C --> M[最终分析与回答]
    M --> B
```

## 5. 项目目录

```text
industrial_agent/
├── knowledge/
│   └── maintenance.txt
├── models/
│   └── bge-small-zh-v1.5/
├── agent.py
├── app.py
├── config.py
├── device_tools.py
├── rag.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

文件说明：

- config.py：大语言模型初始化及 API 配置
- device_tools.py：设备查询、温度检测和能耗计算
- rag.py：知识库切分、向量化及相似度检索
- agent.py：Agent 推理、工具调用和多轮对话
- app.py：Web 界面及设备数据可视化
- knowledge/：工业设备运维知识库
- models/：本地文本向量模型目录

## 6. 安装与运行

### 6.1 创建 Python 环境

建议使用 Python 3.11。

```bash
conda create -n industrial-agent python=3.11 -y
conda activate industrial-agent
```

### 6.2 安装项目依赖

```bash
pip install -r requirements.txt
```

### 6.3 配置 DeepSeek API

在项目根目录创建 `.env` 文件：

```ini
AI_MODEL=deepseek-flash
AI_BASE_URL=https://api.deepseek.com
AI_API_KEY=your_api_key_here
```

请将 API Key 替换为自己的有效密钥。

### 6.4 下载本地 Embedding 模型

本项目使用 BGE-small-zh-v1.5 中文向量模型。

由于模型文件体积较大，GitHub 仓库不包含模型权重，
需要自行下载至指定目录。

```bash
modelscope download --model AI-ModelScope/bge-small-zh-v1.5 --local_dir ./models/bge-small-zh-v1.5
```

### 6.5 启动项目

```bash
streamlit run app.py
```

在浏览器中访问：

http://localhost:8501

## 7. 使用示例

启动系统后，可以输入以下问题：

- 查询电机A的运行状态。
- 电机B的温度是否异常？
- 计算电机C的耗电量。
- 电机温度异常有哪些可能原因？
- 电机A温度是否异常？结合知识库分析原因。
- 对比各设备的运行数据和耗电量。

系统根据用户问题选择相应工具，并结合工具执行结果及知识库信息，
生成辅助运维分析。

## 8. 项目亮点

1. 将大语言模型与工业设备数据相结合，实现自然语言设备查询。

2. 基于 LangChain 实现多工具调用机制，支持复杂任务的分步分析。

3. 使用 BGE 与 FAISS 构建本地中文运维知识库，实现 RAG 检索增强。

4. 实现多轮对话和工具调用记录展示，提高系统交互性与可解释性。

5. 通过 Streamlit 实现工业设备数据可视化与智能问答界面。

6. 采用模块化架构，实现业务工具、知识检索、Agent 和前端界面分离。


## 9. 项目展示

### 9.1 工业设备运行监控面板

采用工业蓝配色及可视化数据卡片设计，实现设备状态统计、
温度异常提示、耗电量对比及设备运行数据展示。

![工业设备运行监控面板](screenshots/dashboard.png)

### 9.2 AI 智能运维问答

基于 DeepSeek 大语言模型、Agent 工具调用及 RAG 运维知识库，
实现设备状态查询、异常原因分析和辅助维护建议生成。

![AI智能运维问答](screenshots/chat.png)

### 9.3 Agent 多工具协同调用

展示 Agent 的工具名称、调用参数及执行结果，
实现工具调用过程的可视化与追踪。

![Agent多工具调用记录](screenshots/tools.png)


## 10. 后续优化方向

- 接入真实工业设备采集数据
- 接入 MQTT、Modbus TCP 等工业通信协议
- 增加历史运行趋势分析
- 增加设备异常预警功能
- 优化知识库检索准确率
- 增加知识来源追踪
- 完善系统测试与部署

## 11. 项目声明

本项目为工业智能运维场景下的学习与技术验证项目。

当前使用模拟设备运行数据，AI 分析结果仅作为辅助参考，
不可直接替代专业人员的现场故障诊断及安全决策。