import json
from pathlib import Path

from langchain.schema import Document


def load_json_docs(file_path: Path, source_type: str) -> list[Document]:
    with open(file_path, encoding="utf-8") as f:
        data = json.load(f)

    docs = []
    for item in data:
        if source_type == "faq":
            text = f"问题：{item['question']}\n回答：{item['answer']}"
            metadata = {
                "source_type": source_type,
                "source_id": item["id"],
                "category": item.get("category", ""),
                "tags": ",".join(item.get("tags", [])),
            }
        elif source_type == "medicine":
            text = (
                f"药品名称：{item['name']}\n"
                f"类别：{item['category']}\n"
                f"功能主治：{item['indications']}\n"
                f"禁忌：{item['contraindications']}\n"
                f"用法用量：{item['usage']}\n"
                f"注意事项：{item['precautions']}"
            )
            metadata = {
                "source_type": source_type,
                "source_id": item["id"],
                "name": item["name"],
                "category": item["category"],
            }
        elif source_type == "tongue_diagnosis":
            text = (
                f"舌象特征：{item['feature']}\n"
                f"描述：{item['description']}\n"
                f"相关证候：{'、'.join(item['associated_conditions'])}"
            )
            metadata = {
                "source_type": source_type,
                "source_id": item["id"],
                "feature": item["feature"],
                "conditions": ",".join(item["associated_conditions"]),
            }
        elif source_type == "chat_logs":
            text = f"用户：{item['user_question']}\n客服：{item['agent_answer']}"
            metadata = {
                "source_type": source_type,
                "source_id": item["id"],
                "tags": ",".join(item.get("tags", [])),
                "resolved": item.get("resolved", True),
            }
        else:
            continue

        docs.append(Document(page_content=text, metadata=metadata))

    return docs


def load_all_seed_data(data_dir: str = "/app/seed_data") -> list[Document]:
    base = Path(data_dir)
    all_docs: list[Document] = []

    sources = [
        ("faq.json", "faq"),
        ("medicine_instructions.json", "medicine"),
        ("tongue_diagnosis.json", "tongue_diagnosis"),
        ("chat_logs.json", "chat_logs"),
    ]

    for filename, source_type in sources:
        file_path = base / filename
        if file_path.exists():
            docs = load_json_docs(file_path, source_type)
            all_docs.extend(docs)

    return all_docs
