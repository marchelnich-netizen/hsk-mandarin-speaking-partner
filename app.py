import os
import time
from typing import Any

import gradio as gr
from dotenv import load_dotenv
from google import genai
from google.genai import errors

from prompt_builder import build_system_prompt

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")
PRIMARY_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
FALLBACK_MODELS = [
    PRIMARY_MODEL,
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]

client = genai.Client(api_key=API_KEY) if API_KEY else None

CUSTOM_CSS = """
.gradio-container { max-width: 1250px !important; margin: auto !important; }
#app-header { text-align: center; padding: 22px 16px 12px; }
#app-title { font-size: 32px; font-weight: 750; margin-bottom: 4px; }
#app-subtitle { font-size: 15px; opacity: 0.75; }
#sidebar-card, #chat-card {
    border: 1px solid rgba(128,128,128,.25);
    border-radius: 16px;
}
#sidebar-card { padding: 18px; }
#chat-card { overflow: hidden; }
#session-status { text-align: center; font-weight: 600; padding: 8px; }
.action-button { min-height: 42px; }
#footer-text { text-align: center; opacity: .65; font-size: 12px; margin-top: 16px; }
"""


def _model_candidates() -> list[str]:
    return list(dict.fromkeys(FALLBACK_MODELS))


def ask_gemini(history_text: str) -> str:
    if client is None:
        return (
            "⚠️ API key belum tersedia. Tambahkan secret `GOOGLE_API_KEY` "
            "di Hugging Face Spaces atau file `.env` saat menjalankan lokal."
        )

    last_error: Exception | None = None
    for model in _model_candidates():
        try:
            response = client.models.generate_content(
                model=model,
                contents=history_text,
            )
            if response.text:
                return response.text.strip()
        except (errors.ServerError, errors.ClientError) as exc:
            last_error = exc
            print(f"Model {model} failed: {exc}")
            time.sleep(1)
        except Exception as exc:  # Keeps the UI alive for unexpected API errors.
            last_error = exc
            print(f"Unexpected Gemini error for {model}: {exc}")

    print(f"All models failed. Last error: {last_error}")
    return "⚠️ Layanan AI sedang tidak tersedia. Silakan coba lagi beberapa saat."


def start_session(level: int):
    level = int(level)
    system_prompt = build_system_prompt(level)

    memory = [
        f"SYSTEM INSTRUCTION:\n{system_prompt}",
        """SYSTEM TASK:
Start a new learning session. Return only ONE practical Mandarin question suitable for the selected HSK level. Add pinyin in parentheses. Do not introduce commands and do not write a long explanation.""",
    ]

    first_question = ask_gemini("\n\n".join(memory))
    onboarding = (
        f"**Selamat datang di sesi HSK {level}.**\n\n"
        "Jawab pertanyaan dalam Mandarin. Gunakan tombol **Hint** saat bingung, "
        "dan **Akhiri Sesi** untuk menerima evaluasi akhir.\n\n"
        f"---\n{first_question}"
    )

    memory.append(f"AI: {first_question}")
    chat_history = [{"role": "assistant", "content": onboarding}]
    return chat_history, memory, f"🟢 Sesi aktif — HSK {level}"


def _normal_reply_instruction(level: int) -> str:
    return f"""SYSTEM TASK:
Evaluate the learner's latest answer and continue the HSK {level} conversation.
Use exactly this compact format:

**Balasan Mandarin**
<one short natural response, followed by ONE new Mandarin question>

**Feedback singkat**
- Grammar: <one concise sentence in Indonesian>
- Vocabulary: <explain at most two useful words>
- Skor jawaban: <one overall score from 0 to 100>
- Versi natural: <one improved Mandarin sentence only when useful>

Rules:
- Do not provide separate category scores.
- Do not repeat translations unless needed to correct a mistake.
- Keep the Indonesian feedback under 90 words.
- Match HSK {level} difficulty.
"""


def _hint_instruction(level: int) -> str:
    return f"""SYSTEM TASK:
The learner needs help answering the most recent Mandarin question at HSK {level}.
Do not advance the conversation. Give:
- 3 short answer ideas in Mandarin
- pinyin and Indonesian meaning for each
- 1 short example answer
Keep the output concise.
"""


def _end_instruction(level: int) -> str:
    return f"""SYSTEM TASK:
End this HSK {level} session. Base the evaluation only on the learner's actual answers.
Use this concise Indonesian format:

## 🏁 Ringkasan Sesi
**Level:** HSK {level}
**Nilai keseluruhan:** <0-100>

**Kekuatan**
- <up to 2 points>

**Perlu ditingkatkan**
- <up to 2 points>

**Kosakata untuk ditinjau**
- <up to 5 words with pinyin and meaning>

**Latihan berikutnya**
<one recommended topic and one concrete practice suggestion>

Do not ask another question.
"""


def respond(message: str, chat_history: list[dict[str, Any]] | None, memory: list[str] | None, level: int):
    chat_history = chat_history or []
    memory = memory or []
    message = (message or "").strip()

    if not message:
        return chat_history, memory, ""

    if not memory:
        warning = "Mulai sesi terlebih dahulu sebelum mengirim jawaban."
        chat_history.append({"role": "assistant", "content": warning})
        return chat_history, memory, ""

    memory.append(f"USER: {message}")
    memory.append(_normal_reply_instruction(int(level)))
    ai_reply = ask_gemini("\n\n".join(memory))
    memory.append(f"AI: {ai_reply}")

    chat_history.extend([
        {"role": "user", "content": message},
        {"role": "assistant", "content": ai_reply},
    ])
    return chat_history, memory, ""


def hint_button(chat_history, memory, level):
    chat_history = chat_history or []
    memory = memory or []
    if not memory:
        chat_history.append({"role": "assistant", "content": "Mulai sesi terlebih dahulu."})
        return chat_history, memory, ""

    memory.append(_hint_instruction(int(level)))
    ai_reply = ask_gemini("\n\n".join(memory))
    memory.append(f"AI HINT: {ai_reply}")
    chat_history.append({"role": "assistant", "content": f"💡 **Hint**\n\n{ai_reply}"})
    return chat_history, memory, ""


def end_button(chat_history, memory, level):
    chat_history = chat_history or []
    memory = memory or []
    if not memory:
        chat_history.append({"role": "assistant", "content": "Belum ada sesi yang dapat diakhiri."})
        return chat_history, memory, "", "⚪ Belum ada sesi aktif"

    memory.append(_end_instruction(int(level)))
    ai_reply = ask_gemini("\n\n".join(memory))
    memory.append(f"AI FINAL: {ai_reply}")
    chat_history.append({"role": "assistant", "content": ai_reply})
    return chat_history, memory, "", "⚫ Sesi telah berakhir"


with gr.Blocks(
    title="HSK Mandarin Speaking Partner",
    theme=gr.themes.Soft(),
    css=CUSTOM_CSS,
) as demo:
    with gr.Column(elem_id="app-header"):
        gr.Markdown(
            """
            <div id="app-title">🀄 HSK Mandarin Speaking Partner</div>
            <div id="app-subtitle">
                Latihan percakapan Mandarin sesuai level HSK dengan feedback grammar dan vocabulary.
            </div>
            """
        )

    memory_state = gr.State([])

    with gr.Row(equal_height=False):
        with gr.Column(scale=1, min_width=280, elem_id="sidebar-card"):
            gr.Markdown("### Pengaturan Sesi")
            level = gr.Dropdown(
                choices=[
                    ("HSK 1 — Beginner", 1),
                    ("HSK 2 — Elementary", 2),
                    ("HSK 3 — Intermediate", 3),
                    ("HSK 4 — Upper Intermediate", 4),
                    ("HSK 5 — Advanced", 5),
                    ("HSK 6 — Proficient", 6),
                ],
                value=1,
                label="Pilih Level HSK",
                info="Kosakata dari level sebelumnya juga akan digunakan.",
            )
            start_button = gr.Button("▶ Mulai Sesi", variant="primary")
            session_status = gr.Markdown("⚪ Belum ada sesi aktif", elem_id="session-status")
            gr.Markdown(
                """
                ### Cara Menggunakan
                1. Pilih level HSK.
                2. Klik **Mulai Sesi**.
                3. Jawab menggunakan Hanzi.
                4. Gunakan **Hint** jika kesulitan.
                5. Klik **Akhiri Sesi** untuk evaluasi.

                ### Fitur
                - Percakapan bertingkat HSK
                - Feedback grammar dan vocabulary
                - Saran jawaban natural
                - Hint kontekstual
                - Evaluasi akhir sesi
                """
            )

        with gr.Column(scale=3, min_width=600):
            chatbot = gr.Chatbot(
                label="Percakapan",
                height=460,
                elem_id="chat-card",
                placeholder="Pilih level HSK dan klik Mulai Sesi.",
            )
            user_input = gr.Textbox(
                label="Jawaban Anda",
                placeholder="Tulis jawaban dalam Hanzi. Contoh: 我的爱好是游泳",
                lines=2,
                max_lines=4,
            )
            with gr.Row():
                send_button = gr.Button("➤ Kirim Jawaban", variant="primary", scale=2, elem_classes=["action-button"])
                hint_btn = gr.Button("💡 Hint", variant="secondary", scale=1, elem_classes=["action-button"])
                end_btn = gr.Button("🏁 Akhiri Sesi", variant="stop", scale=1, elem_classes=["action-button"])

    gr.Markdown(
        """
        <div id="footer-text">
            Respons AI dapat mengandung kesalahan. Gunakan sebagai partner latihan, bukan pengganti guru Mandarin.
        </div>
        """
    )

    start_button.click(start_session, [level], [chatbot, memory_state, session_status])
    send_button.click(respond, [user_input, chatbot, memory_state, level], [chatbot, memory_state, user_input])
    user_input.submit(respond, [user_input, chatbot, memory_state, level], [chatbot, memory_state, user_input])
    hint_btn.click(hint_button, [chatbot, memory_state, level], [chatbot, memory_state, user_input])
    end_btn.click(end_button, [chatbot, memory_state, level], [chatbot, memory_state, user_input, session_status])


if __name__ == "__main__":
    demo.launch()
