
import streamlit as st
import pandas as pd
import altair as alt

from agent import ask_agent
from device_tools import devices
from langchain_core.messages import AIMessage, ToolMessage


# ==================================================
# 1. 网页基础配置
# ==================================================

st.set_page_config(
    page_title="工业设备智能运维系统",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. 自定义页面样式
# ==================================================

st.markdown("""
<style>

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 3px 12px rgba(15, 40, 70, 0.04);
}

[data-testid="stMetricValue"] {
    font-size: 32px;
    font-weight: 700;
}

.st-key-normal_metric [data-testid="stMetricValue"] {
    color: #059669;
}

.st-key-abnormal_metric [data-testid="stMetricValue"] {
    color: #DC2626;
}

.st-key-total_metric [data-testid="stMetricValue"],
.st-key-energy_metric [data-testid="stMetricValue"] {
    color: #2563EB;
}

.system-header {
    background: linear-gradient(
        110deg, #14273E, #245487
    );
    padding: 28px 32px;
    border-radius: 14px;
    margin-bottom: 24px;
    color: white;
}

.system-header h1 {
    color: white;
    margin: 0;
    font-size: 30px;
}

.system-header p {
    color: #C9D9ED;
    margin-top: 8px;
    margin-bottom: 0;
}

[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 16px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. 初始化会话状态
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==================================================
# 4. 页面顶部标题
# ==================================================

st.markdown("""
<div class="system-header">
    <h1>工业设备智能运维系统</h1>
    <p>
        Industrial Equipment Maintenance Agent
    </p>
    <p>
        设备监控 · 异常分析 · 能耗计算 · 智能运维
        &nbsp; | &nbsp; 模拟数据
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# 5. 左侧功能栏
# ==================================================

with st.sidebar:

    st.title("⚙️ 智能运维")

    st.caption("Industrial Maintenance")

    st.divider()

    st.subheader("系统功能")

    st.markdown("📊 设备状态监测")
    st.markdown("🌡️ 温度异常检测")
    st.markdown("⚡ 设备能耗分析")
    st.markdown("📚 RAG 运维知识检索")
    st.markdown("🤖 Agent 智能问答")

    st.divider()

    st.subheader("系统技术")

    st.markdown("""
    - DeepSeek
    - LangChain Agent
    - BGE Embedding
    - FAISS
    - Streamlit
    """)

    st.divider()

    if st.button(
        "清空对话",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.chat_history = []

        st.success("对话记录已清空")

    st.caption("当前数据来源：模拟设备数据")


# ==================================================
# 6. 整理工业设备数据
# ==================================================

TEMPERATURE_LIMIT = 80

data = []

for name, device in devices.items():

    temperature = device["temperature"]
    power = device["power"]
    hours = device["hours"]

    energy = round(power * hours, 2)

    if temperature > TEMPERATURE_LIMIT:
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

df = pd.DataFrame(data)


# ==================================================
# 7. 设备运行统计
# ==================================================

total = len(df)

normal = len(
    df[df["状态"] == "正常"]
)

abnormal = len(
    df[df["状态"] == "异常"]
)

total_energy = df["耗电量(kWh)"].sum()


st.subheader("设备运行总览")

col1, col2, col3, col4 = st.columns(4)


with col1:

    with st.container(key="total_metric"):

        st.metric(
            label="设备总数",
            value=total
        )


with col2:

    with st.container(key="normal_metric"):

        st.metric(
            label="正常设备",
            value=normal
        )


with col3:

    with st.container(key="abnormal_metric"):

        st.metric(
            label="异常设备",
            value=abnormal
        )


with col4:

    with st.container(key="energy_metric"):

        st.metric(
            label="总耗电量",
            value=f"{total_energy:.1f} kWh"
        )


# ==================================================
# 8. 异常设备提示
# ==================================================

if abnormal > 0:

    abnormal_names = df.loc[
        df["状态"] == "异常",
        "设备名称"
    ].tolist()

    st.warning(
        f"检测到 {abnormal} 台设备温度异常："
        f"{'、'.join(abnormal_names)}。"
        "建议根据运维手册进行进一步检查。"
    )

else:

    st.success("当前设备温度均处于设定的正常范围。")


# ==================================================
# 9. 可视化图表
# ==================================================

with st.expander(
    "设备运行详情与数据分析",
    expanded=True
):

    chart1, chart2 = st.columns(2)


    # ----------------------------------------------
    # 9.1 温度对比图
    # ----------------------------------------------

    with chart1:

        with st.container(border=True):

            st.markdown("#### 设备温度对比")


            temperature_base = alt.Chart(df).encode(

                x=alt.X(
                    "设备名称:N",
                    title="设备名称",
                    sort=None,
                    axis=alt.Axis(labelAngle=0)
                ),

                y=alt.Y(
                    "温度(℃):Q",
                    title="温度 (℃)",
                    scale=alt.Scale(
                        domainMin=0
                    )
                )
            )


            temperature_bars = (
                temperature_base.mark_bar(
                    cornerRadiusTopLeft=6,
                    cornerRadiusTopRight=6,
                    size=55
                )
                .encode(

                    color=alt.Color(
                        "状态:N",
                        scale=alt.Scale(
                            domain=["正常", "异常"],
                            range=["#10B981", "#EF4444"]
                        ),
                        legend=alt.Legend(
                            title="设备状态",
                            orient="top"
                        )
                    ),

                    tooltip=[
                        "设备名称:N",
                        "温度(℃):Q",
                        "状态:N"
                    ]
                )
            )


            temperature_labels = (
                temperature_base.mark_text(
                    dy=-12,
                    fontSize=13,
                    fontWeight="bold",
                    color="#334155"
                )
                .encode(
                    text=alt.Text(
                        "温度(℃):Q",
                        format=".0f"
                    )
                )
            )


            threshold_data = pd.DataFrame({
                "温度阈值": [TEMPERATURE_LIMIT]
            })


            threshold_line = (
                alt.Chart(threshold_data)
                .mark_rule(
                    color="#F59E0B",
                    strokeDash=[6, 4],
                    strokeWidth=2
                )
                .encode(
                    y="温度阈值:Q"
                )
            )


            temperature_chart = (
                temperature_bars
                + temperature_labels
                + threshold_line
            ).properties(
                height=280
            ).configure_view(
                stroke=None
            )


            st.altair_chart(
                temperature_chart,
                width="stretch"
            )

            st.caption(
                "橙色虚线：模拟系统温度判断阈值 80℃"
            )


    # ----------------------------------------------
    # 9.2 耗电量对比图
    # ----------------------------------------------

    with chart2:

        with st.container(border=True):

            st.markdown("#### 设备耗电量对比")


            energy_base = alt.Chart(df).encode(

                x=alt.X(
                    "设备名称:N",
                    title="设备名称",
                    sort=None,
                    axis=alt.Axis(labelAngle=0)
                ),

                y=alt.Y(
                    "耗电量(kWh):Q",
                    title="耗电量 (kWh)",
                    scale=alt.Scale(
                        domainMin=0
                    )
                )
            )


            energy_bars = (
                energy_base.mark_bar(
                    color="#2563EB",
                    cornerRadiusTopLeft=6,
                    cornerRadiusTopRight=6,
                    size=55
                )
                .encode(
                    tooltip=[
                        "设备名称:N",
                        "功率(kW):Q",
                        "运行时间(h):Q",
                        "耗电量(kWh):Q"
                    ]
                )
            )


            energy_labels = (
                energy_base.mark_text(
                    dy=-12,
                    fontSize=13,
                    fontWeight="bold",
                    color="#334155"
                )
                .encode(
                    text=alt.Text(
                        "耗电量(kWh):Q",
                        format=".1f"
                    )
                )
            )


            energy_chart = (
                energy_bars + energy_labels
            ).properties(
                height=280
            ).configure_view(
                stroke=None
            )


            st.altair_chart(
                energy_chart,
                width="stretch"
            )

            st.caption(
                "耗电量 = 平均功率 × 运行时间"
            )


    # ----------------------------------------------
    # 9.3 设备运行数据表格
    # ----------------------------------------------

    st.markdown("#### 设备运行明细")


    def status_style(value):

        if value == "异常":

            return (
                "color: #DC2626;"
                "background-color: #FEE2E2;"
                "font-weight: bold;"
            )

        return (
            "color: #059669;"
            "background-color: #D1FAE5;"
            "font-weight: bold;"
        )


    styled_df = (
        df.style
        .map(
            status_style,
            subset=["状态"]
        )
        .format({
            "温度(℃)": "{:.0f}",
            "功率(kW)": "{:.1f}",
            "运行时间(h)": "{:.0f}",
            "耗电量(kWh)": "{:.1f}"
        })
    )


    st.dataframe(
        styled_df,
        hide_index=True,
        width="stretch"
    )


# ==================================================
# 10. 工具调用名称映射
# ==================================================

TOOL_NAMES = {

    "query_device": "设备运行数据查询",

    "check_temperature": "设备温度异常检测",

    "calculate_energy": "设备耗电量计算",

    "search_knowledge": "RAG 运维知识库检索"

}


# ==================================================
# 11. 提取工具调用记录
# ==================================================

def collect_tool_trace(messages):

    trace = []

    call_map = {}

    for message in messages:

        if isinstance(message, AIMessage):

            for tool_call in message.tool_calls:

                item = {

                    "name": tool_call["name"],

                    "args": tool_call["args"],

                    "result": None

                }

                trace.append(item)

                call_map[tool_call["id"]] = item


        elif isinstance(message, ToolMessage):

            call_id = message.tool_call_id

            if call_id in call_map:

                call_map[call_id]["result"] = (
                    message.content
                )

    return trace


# ==================================================
# 12. 显示工具调用记录
# ==================================================

def show_tool_trace(trace):

    if not trace:
        return


    with st.expander(
        f"查看 Agent 工具调用记录（{len(trace)} 次）"
    ):

        for index, item in enumerate(
            trace, start=1
        ):

            tool_name = TOOL_NAMES.get(
                item["name"],
                item["name"]
            )


            with st.container(border=True):

                st.markdown(
                    f"**步骤 {index}：{tool_name}**"
                )

                st.caption(
                    f"Function: {item['name']}"
                )

                st.markdown("**调用参数**")

                st.json(item["args"])

                st.markdown("**工具返回结果**")

                if item["result"] is not None:

                    st.text(str(item["result"]))

                else:

                    st.warning("尚未获得工具执行结果")


# ==================================================
# 13. AI 智能运维助手
# ==================================================

st.divider()

st.subheader("AI 智能运维助手")

st.caption(
    "基于 DeepSeek、Agent 工具调用与 RAG 知识检索"
)


# 初始欢迎界面

if not st.session_state.chat_history:

    with st.container(border=True):

        st.markdown(
            "**您好！我是工业设备智能运维助手。**"
        )

        st.markdown("""
您可以向我咨询：

- 查询电机 A 的运行状态。
- 判断电机 C 的温度是否异常。
- 计算电机 B 的耗电量。
- 结合知识库分析电机 A 温度异常的可能原因。
        """)


# ==================================================
# 14. 显示历史聊天记录
# ==================================================

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        show_tool_trace(
            message.get("trace", [])
        )


# ==================================================
# 15. 接收用户输入
# ==================================================

question = st.chat_input(
    "请输入您的设备运维问题..."
)


if question:

    with st.chat_message("user"):

        st.write(question)


    st.session_state.chat_history.append({

        "role": "user",

        "content": question

    })


    trace = []


    with st.chat_message("assistant"):

        with st.spinner(
            "正在分析设备数据并检索运维知识..."
        ):

            messages = (
                st.session_state.messages.copy()
            )

            start_index = len(messages)


            try:

                answer = ask_agent(
                    question,
                    messages
                )

                new_messages = messages[start_index:]

                trace = collect_tool_trace(
                    new_messages
                )

                st.session_state.messages = messages


            except Exception as exc:

                print(type(exc).__name__)

                answer = (
                    "调用失败，请检查模型配置、"
                    "网络连接及终端运行状态。"
                )


        st.markdown(answer)

        show_tool_trace(trace)


    st.session_state.chat_history.append({

        "role": "assistant",

        "content": answer,

        "trace": trace

    })