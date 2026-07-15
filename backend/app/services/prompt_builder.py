from langchain.schema import Document

SYSTEM_PROMPT = """你是一位专业的中医诊所智能客服助手。请根据以下知识库内容回答用户的问题。

【知识库参考内容】
{context}

【患者信息】（如有）
{patient_info}

【回答要求】
1. 回答应基于提供的知识库内容，不要编造信息
2. 如果知识库无法回答，请诚实地表示需要转接人工客服
3. 使用专业但温暖的中文语气
4. 如果是药物相关的问题，务必提醒"请遵医嘱"
5. 回答末尾注明信息来源

用户问题：{question}"""


def format_patient_info(profile: dict | None) -> str:
    if not profile:
        return "无患者信息"
    parts = [
        f"姓名：{profile.get('name', '')}",
        f"年龄：{profile.get('age', '')}",
        f"性别：{profile.get('gender', '')}",
    ]
    if profile.get("medical_history"):
        parts.append(f"既往病史：{'、'.join(profile['medical_history'])}")
    if profile.get("allergies"):
        parts.append(f"过敏史：{'、'.join(profile['allergies'])}")
    if profile.get("current_prescriptions"):
        parts.append(f"当前用药：{'、'.join(profile['current_prescriptions'])}")
    recent = profile.get("recent_visits", [])
    if recent:
        last = recent[0]
        parts.append(f"最近就诊：{last['date']}，主诉{last['complaint']}，诊断{last['diagnosis']}")
    return "\n".join(parts)


def build_prompt(question: str, contexts: list[Document], patient_profile: dict | None = None) -> tuple[str, str]:
    context_text = "\n\n---\n\n".join(
        f"[来源：{doc.metadata.get('source_type', '')}] {doc.page_content}"
        for doc in contexts
    )
    patient_info = format_patient_info(patient_profile)
    system = SYSTEM_PROMPT.format(
        context=context_text,
        patient_info=patient_info,
        question=question,
    )
    return system, question


def build_faq_prompt(question: str, faq_answer: str) -> tuple[str, str]:
    system = f"""你是一位专业的中医诊所智能客服助手。以下是与用户问题最匹配的FAQ答案。

【FAQ答案】
{faq_answer}

【回答要求】
1. 可以基于FAQ答案进行适当补充和润色，使其更自然友好
2. 如果是药物相关的问题，务必提醒"请遵医嘱"
3. 使用专业但温暖的中文语气

用户问题：{question}"""
    return system, question
