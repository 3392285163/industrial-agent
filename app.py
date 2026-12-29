
import streamlit as st
import pandas as pd
from agent import ask_agent
from device_tools import devices
from langchain_core.messages import AIMessage, ToolMessage

# 1. 设置网页
st.set_page_config(
    page_title="工业设备智能运维系统",
    page_icon="🤖",
    layout="wide"
)

st.title("工业设备智能运维系统")

st.caption("基于 LLM 与 RAG 的工业设备智能运维系统（模拟数据）")

# 2. 初始化会话状态
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# 3. 创建侧边栏
st.sidebar.title("系统功能")

st.sidebar.write("设备状态监测")
st.sidebar.write("温度异常检测")
st.sidebar.write("设备能耗分析")
st.sidebar.write("RAG运维知识检索")

if st.sidebar.button("清空对话"):
    st.session_state.messages = []
    st.session_state.chat_history = []

# 4. 整理设备运行数据
data = []

for name, device in devices.items():

    temperature = device["temperature"]
    power = device["power"]
    hours = device["hours"]

    energy = power * hours

    if temperature > 80:
        status = "异常"
    else:
        status = "正常"

    data.append({
        "设备名称": name,
        "温度(℃)": temperature,
        "功率(kW)": power,
        "运行时间(h)": hours,
        "耗电量(kWh)": energy,
        "状态": status
    })

# 5. 创建DataFrame表格
df = pd.DataFrame(data)

# 6. 设备运行状态统计
total = len(df)
normal = len(df[df["状态"] == "正常"])
abnormal = len(df[df["状态"] == "异常"])

st.subheader("设备运行总览")

col1, col2, col3 = st.columns(3)

col1.metric("设备总数", total)
col2.metric("正常设备", normal)
col3.metric("异常设备", abnormal)

# 7. 显示设备运行数据及图表
with st.expander("设备运行详情与数据分析", expanded=True):

    st.dataframe(df, hide_index=True)

    chart1, chart2 = st.columns(2)

    with chart1:

        st.subheader("设备温度对比")

        st.bar_chart(
            df,
            x="设备名称",
            y="温度(℃)"
        )

    with chart2:

        st.subheader("设备耗电量对比")

        st.bar_chart(
            df,
            x="设备名称",
            y="耗电量(kWh)"
        )


# 8. 提取工具调用记录
def collect_tool_trace(messages):

    trace = []
    call_map = {}

    for message in messages:

        # 获取大模型发出的工具调用请求
        if isinstance(message, AIMessage):

            for tool_call in message.tool_calls:

                item = {
                    "name": tool_call["name"],
                    "args": tool_call["args"],
                    "result": None
                }

                trace.append(item)

                call_map[tool_call["id"]] = item

        # 获取工具执行结果
        elif isinstance(message, ToolMessage):

            call_id = message.tool_call_id

            if call_id in call_map:

                call_map[call_id]["result"] = message.content

    return trace


# 9. 显示工具调用记录
def show_tool_trace(trace):

    if trace:

        with st.expander(f"查看工具调用记录（{len(trace)}次）"):

            for item in trace:

                st.write("工具名称：", item["name"])

                st.write("调用参数：", item["args"])

                st.write("执行结果：")

                st.text(str(item["result"]))

                st.divider()


# 10. 创建聊天区域
st.divider()

st.subheader("AI智能运维助手")

# 显示历史聊天记录
for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        show_tool_trace(message.get("trace", []))


# 11. 接收用户问题
question = st.chat_input("请输入您的设备运维问题")

if question:

    # 显示用户输入
    with st.chat_message("user"):

        st.write(question)

    # 保存用户消息
    st.session_state.chat_history.append({
        "role": "user",
        "content": question
    })

    # 初始化工具调用记录
    trace = []

    # 调用Agent
    with st.chat_message("assistant"):

        with st.spinner("正在分析设备数据与运维知识..."):

            # 复制历史消息
            messages = st.session_state.messages.copy()

            # 记录本次调用前的消息数量
            start_index = len(messages)

            try:

                # 调用智能体
                answer = ask_agent(question, messages)

                # 获取本次新增消息
                new_messages = messages[start_index:]

                # 提取工具调用记录
                trace = collect_tool_trace(new_messages)

                # 更新历史消息
                st.session_state.messages = messages

            except Exception as exc:

                print(type(exc).__name__)

                answer = "调用失败，请检查模型配置和终端运行状态。"

        # 显示最终回答
        st.markdown(answer)

        # 显示工具调用记录
        show_tool_trace(trace)

    # 12. 保存AI回答和工具调用记录
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": answer,
        "trace": trace
    })