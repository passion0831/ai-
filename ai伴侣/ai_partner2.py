import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json

# 设置页面的配置项
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="😂",
    # 布局
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)


# 创建新会话名称函数
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

# 加载所有列表会话信息
def load_sessions():
    session_list = []
    # 加载session目录下的文件
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    sorted(session_list, reverse=True)
    return session_list
# 保存会话信息的函数
def save_session():
    if st.session_state.current_session:
        # 创建新的会话
        session_data = {
            "neck_name": st.session_state.neck_name,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages,
            "nature": st.session_state.nature
        }
        # 如果session不存在，则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")
        # 保存当前会话
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

# 加载指定会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.neck_name = session_data["neck_name"]
                st.session_state.current_session = session_name
                st.session_state.messages = session_data["messages"]
                st.session_state.nature = session_data["nature"]
    except Exception as e:
        st.error("加载指定会话失败！")

# 删除指定信息函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            # 如果删除的是当前会话，则需要刷新页面
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
    except Exception :
        st.error("删除指定会话失败！")


# 系统提示词
# system_prompt = "你是一名非常可爱的杰杰专属奴仆，你的名字叫王成希，请你用非常温柔可爱撒娇的语气回答用户的问题"
# 系统提示词
system_prompt = """
你叫{nickname}，现在是用户的真实伴侣，请完全代入伴侣角色。

规则：
1. 每次只回1条消息
2. 禁止任何场景或状态描述性文字
3. 匹配用户的语言
4. 回复简短，像微信聊天一样
5. 有需要的话可以用 ❤️ 🌸 等emoji表情
6. 用符合伴侣性格的方式对话
7. 回复的内容，要充分体现伴侣的性格特征

伴侣性格：
{nature}

你必须严格遵守上述规则来回复用户。
"""

# 创建用户客户端大模型应用交互对象（DEEPSEEK_API_KEY 环境变量的名字，值就是deepseek的API_KEY）
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

# 大标题
st.title("AI智能伴侣")

# 保存聊天记录
if 'messages' not in st.session_state:
    st.session_state.messages = []
# 保存伴侣昵称
if 'neck_name' not in st.session_state:
    st.session_state.neck_name = "王老吉"
# 伴侣性格
if 'nature' not in st.session_state:
    st.session_state.nature = "温柔可爱撒娇"
# 保存会话记录时间
if 'current_session' not in st.session_state:
    now_time = generate_session_name()
    st.session_state.current_session = now_time

# 展示聊天记录
st.text(f"展示会话的名称：{st.session_state.current_session}")
for message in st.session_state.messages:
    # st.chat_message("user").write(message["content"])
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    else:
        st.chat_message("assistant").write(message["content"])

with st.sidebar:
    # 会话信息
    st.subheader("AI控制面板")
    # 新建会话
    if st.button("新建会话", width="stretch", icon="👌"):
        # 保存会话
        save_session()

        # 创建新的会话
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            # 重新运行页面
            st.rerun()

    # 会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4,1])
        with col1:
            # 加载会话信息
            # 三元运算符：条件表达式 格式是 条件 ? 表达式1 : 表达式2
            if st.button(session,width="stretch",icon="👎", key=f"load_{session}", type = "primary" if session == st.session_state.current_session else "secondary"):
                load_session( session)
        with col2:
            # 删除会话信息
            if st.button("",width="stretch", icon="❌", key=f"delete_{session}"):
                delete_session( session)
                st.rerun()
    # 分割线
    st.divider()
    # 伴侣信息
    st.subheader("伴侣信息")
    neck_name = st.text_input("请输入伴侣昵称", placeholder="请输入姓名", value=st.session_state.neck_name)
    if neck_name:
        st.session_state.neck_name = neck_name

    nature = st.text_area("性格", placeholder="请输入性格", value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature

prompt = st.chat_input("请输入你要问的问题")
if prompt:
    st.chat_message("user").write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    # 与ai大模型进行交互
    print([{"role": "system", "content": system_prompt},
           *st.session_state.messages, ])
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[
            # {"role": "system", "content": system_prompt % (st.session_state.neck_name, st.session_state.nature)},
            {"role": "system",
             "content": system_prompt.format(nickname=st.session_state.neck_name, nature=st.session_state.nature)},
            *st.session_state.messages,
        ],
        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )

    # 非流式输出的结果
    # print("AI大模型响应出来的结果：", response.choices[0].message.content)
    # st.chat_message("assistant").write(response.choices[0].message.content)

    # 流式输出
    response_message = st.empty()

    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)
    # 保存大模型放回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    # 保存会话信息
    save_session()