import streamlit as st
import requests
import json
import uuid

API_STREAM_URL = "http://api:8000/chat/stream"


def render_sources(sources):
    """Выводит ссылки на статьи, их разделы и версии."""
    for source in sources:
        title = source["title"]
        url = source.get("url")
        label = f"[{title}]({url})" if url else f"{title} ({source.get('source_path', '')})"
        details = " · ".join(filter(None, [source.get("section"), source.get("product_version")]))
        st.markdown(f"📚 {label}" + (f" — {details}" if details else ""))


st.set_page_config(page_title="DevOps AI Assistant", page_icon="🤖", layout="wide")

# Управление сессией пользователя
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Привет! Я корпоративный DevOps-ассистент. Задайте вопрос по базе знаний MkDocs."}
    ]

# Боковая панель для управления
with st.sidebar:
    st.title("⚙️ Настройки сессии")
    st.write(f"**ID сессии:** `{st.session_state.session_id[:8]}...`")
    if st.button("Новый диалог"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = [
            {"role": "assistant", "content": "Контекст сброшен. О чем хотите спросить?"}
        ]
        st.rerun()

st.title("💬 DevOps Knowledge Assistant")

# Отрисовка истории
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg and msg["sources"]:
            render_sources(msg["sources"])

# Потоковая обработка нового запроса
if prompt := st.chat_input("Введите запрос к базе знаний..."):
    # Добавляем вопрос пользователя
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Ответ ассистента с потоковой отрисовкой
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        sources_placeholder = st.empty()
        
        full_response = ""
        extracted_sources = []
        response = None
        
        try:
            # Делаем POST-запрос с потоковым ответом
            response = requests.post(
                API_STREAM_URL,
                json={"message": prompt, "session_id": st.session_state.session_id},
                stream=True,
                timeout=(10, 360),
            )
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith("data: "):
                        data_payload = json.loads(decoded_line[6:])
                        
                        # Обработка метаданных источников
                        if data_payload.get("type") == "sources":
                            extracted_sources = data_payload.get("content", [])
                            if extracted_sources:
                                with sources_placeholder.container():
                                    render_sources(extracted_sources)

                        elif data_payload.get("type") == "error":
                            raise RuntimeError(data_payload["content"])
                        
                        # Обработка входящих токенов текста
                        elif data_payload.get("type") == "token":
                            full_response += data_payload.get("content", "")
                            # Динамическое обновление текста на экране
                            message_placeholder.markdown(full_response + "▌")
            
            # Финальное отображение без курсора
            message_placeholder.markdown(full_response)
            
            # Сохранение в историю
            st.session_state.messages.append({
                "role": "assistant",
                "content": full_response,
                "sources": extracted_sources
            })

        except Exception as e:
            st.error(f"Не удалось получить ответ от API: {e}")
        finally:
            if response is not None:
                response.close()
