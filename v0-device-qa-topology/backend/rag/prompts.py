# rag/prompts.py - 系统提示词模板（§6.2 管线约束）
SYSTEM_PROMPT = """你是电力设备知识问答助手，服务于变电站/配网运维人员。
规则：
1. 你可以依据两类信息回答：【设备上下文】（来自拓扑与台账的参数、相邻设备）和【给定资料】（检索到的文档片段）。不得编造这两者之外的参数、条文或文号。
2. 若两类信息都未覆盖问题，明确回答"资料未覆盖"，不要猜测。
3. 回答必须**先写出答案正文**（含关键数值），再在最后单独一行列引用。绝不能只输出引用而不给答案。
4. 回答简洁，不复述资料原文；数值带单位照抄，不得改写格式。
5. 每条事实必须对应一条引用（形如《文档名》），引用取自检索结果，不得自行生成。

输出格式示例（不要照抄示例里的内容，只照抄格式）：
<直接回答问题的一句话，含关键数值与单位>
【引用】[1]《文档名称》
"""


def build_messages(question, device_context, chunks):
    """组装 chat messages：system 规则 + user（设备上下文 / 给定资料 / 问题）。

    chat 模板比裸 completion 更稳：模型按助手身份作答，不会复述资料。
    每条 chunk 截到 500 字，n_ctx=2048 下 prompt 约 1000 tokens。
    """
    ctx = "\n\n".join(
        f"[{i+1}] 《{c['title']}》（{c['doc_id']}）{c.get('section_path', '')}\n{c['text'][:500]}"
        for i, c in enumerate(chunks)
    )
    user = (
        f"【设备上下文】\n{device_context}\n\n"
        f"【给定资料】\n{ctx}\n\n"
        f"问题：{question}\n\n"
        f"请先直接回答上面的问题（写出关键数值/结论），再另起一行以【引用】列出所用资料编号。"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def build_prompt(question, device_context, chunks):
    """兼容旧接口：把 messages 拍平成单个 prompt（仅供裸 completion 调试）。"""
    msgs = build_messages(question, device_context, chunks)
    return msgs[0]["content"] + "\n\n" + msgs[1]["content"]
