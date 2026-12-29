
from config import get_model
from device_tools import query_device
from device_tools import check_temperature
from device_tools import calculate_energy
from rag import search_knowledge
from langchain_core.tools import StructuredTool
from langchain_core.messages import HumanMessage, ToolMessage


query_tool = StructuredTool.from_function(
    func=query_device,
    description="查询指定设备的运行数据"
)

temperature_tool = StructuredTool.from_function(
    func=check_temperature,
    description="检查指定设备的温度是否异常"
)

energy_tool = StructuredTool.from_function(
    func=calculate_energy,
    description="计算指定设备的耗电量"
)

knowledge_tool = StructuredTool.from_function(
    func=search_knowledge,
    description="检索工业设备运维手册、故障原因和维护知识"
)


tools = [
    query_tool,
    temperature_tool,
    energy_tool,
    knowledge_tool
]


tool_dict = {
    "query_device": query_tool,
    "check_temperature": temperature_tool,
    "calculate_energy": energy_tool,
    "search_knowledge": knowledge_tool
}


model = get_model()
model_with_tools = model.bind_tools(tools)



def ask_agent(question, messages):

    messages.append(HumanMessage(content=question))

    # 最多执行5轮模型决策
    for round_number in range(5):

        response = model_with_tools.invoke(messages)

        messages.append(response)

        # 如果没有工具调用，返回最终回答
        if not response.tool_calls:

            if "DSML" in str(response.content):
                raise RuntimeError("模型工具调用格式异常")

            return response.content

        # 执行本轮选择的工具
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            selected_tool = tool_dict[tool_name]

            result = selected_tool.invoke(tool_args)

            print("调用工具：", tool_name)
            print("执行结果：", result)

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )

    raise RuntimeError("超过最大工具调用轮数")


if __name__ == "__main__":

    messages = []

    print("工业设备智能运维助手已启动")

    while True:
        question = input("\n请输入您的设备运维问题：")

        if question == "退出":
            break

        answer = ask_agent(question, messages)

        print("AI回答：", answer)






   
