import streamlit as st
import joblib
import numpy as np
import random

# =========================
# Настройка страницы
# =========================
st.set_page_config(page_title="AI Профориентатор", page_icon="🎓", layout="centered")

# =========================
# ДИЗАЙН (CSS)
# =========================
st.markdown("""
<style>
[data-testid="stAppViewContainer"]{
    background: radial-gradient(1200px 600px at 10% 10%, #e8f3ff 0%, transparent 60%),
                radial-gradient(1200px 600px at 90% 20%, #ffeaf1 0%, transparent 55%),
                linear-gradient(180deg, #f7f9fc 0%, #f3f6fb 100%);
}
.main .block-container{
    padding-top: 2rem;
    padding-bottom: 2.5rem;
    max-width: 980px;
}
section[data-testid="stSidebar"]{
    background: linear-gradient(180deg, #0b1220 0%, #0f1b33 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}
section[data-testid="stSidebar"] *{
    color: #e9eefc !important;
}
section[data-testid="stSidebar"] .stInfo{
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 16px;
}
h1, h2, h3{ letter-spacing: -0.4px; }
h1{ font-weight: 800 !important; }
.small-muted{
    color: rgba(20, 25, 40, 0.65);
    font-size: 0.95rem;
}
.card{
    background: rgba(255,255,255,0.75);
    border: 1px solid rgba(20, 25, 40, 0.08);
    border-radius: 20px;
    padding: 18px 18px;
    box-shadow: 0 10px 30px rgba(18, 30, 70, 0.08);
    backdrop-filter: blur(8px);
}
.card:hover{
    transform: translateY(-1px);
    transition: 0.18s ease;
}
.badge{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border-radius: 999px;
    font-size: 0.85rem;
    background: rgba(2, 136, 209, 0.10);
    border: 1px solid rgba(2, 136, 209, 0.25);
    color: #0b3a55;
    margin-bottom: 10px;
}
[data-testid="stTextInput"] input{
    border-radius: 14px !important;
    border: 1px solid rgba(20, 25, 40, 0.14) !important;
    padding: 0.9rem 0.95rem !important;
    background: rgba(255,255,255,0.85) !important;
}
[data-testid="stTextInput"] input:focus{
    box-shadow: 0 0 0 4px rgba(255,75,75,0.12) !important;
    border-color: rgba(255,75,75,0.45) !important;
}
[data-testid="stRadio"]{
    padding: 10px 12px;
    border-radius: 16px;
    border: 1px solid rgba(20, 25, 40, 0.10);
    background: rgba(255,255,255,0.6);
}
[data-testid="stRadio"] label{ font-weight: 600; }
[data-testid="stRadio"] div[role="radiogroup"] > label{
    border-radius: 12px;
    padding: 10px 10px;
    margin: 6px 0;
    border: 1px solid rgba(20, 25, 40, 0.08);
    background: rgba(255,255,255,0.75);
}
[data-testid="stRadio"] div[role="radiogroup"] > label:hover{
    border-color: rgba(2, 136, 209, 0.35);
    background: rgba(2, 136, 209, 0.06);
}
.stButton>button{
    width: 100%;
    border-radius: 16px;
    height: 3.2em;
    background: linear-gradient(135deg, #ff4b4b 0%, #ff2d7d 100%);
    color: white;
    border: none;
    font-weight: 700;
    letter-spacing: 0.2px;
    box-shadow: 0 12px 25px rgba(255, 75, 75, 0.22);
}
.stButton>button:hover{
    filter: brightness(1.03);
    transform: translateY(-1px);
    transition: 0.18s ease;
}
.result-box{
    padding: 18px 18px;
    border-radius: 18px;
    background: linear-gradient(135deg, rgba(12,18,32,0.95) 0%, rgba(20,26,44,0.95) 100%);
    border: 1px solid rgba(255,255,255,0.10);
    box-shadow: 0 18px 40px rgba(10, 15, 25, 0.25);
    animation: pop 0.35s ease-out;
}
.result-box h3{ margin: 0 0 8px 0; color: #ffffff; }
.result-box p{ margin: 0; color: rgba(255,255,255,0.86); }
.result-pill{
    display: inline-block;
    margin-top: 10px;
    padding: 8px 12px;
    border-radius: 999px;
    background: rgba(2, 136, 209, 0.18);
    border: 1px solid rgba(2, 136, 209, 0.35);
    color: #d8f0ff;
    font-weight: 700;
}
@keyframes pop{
    from { transform: scale(0.98); opacity: 0.0; }
    to   { transform: scale(1.00); opacity: 1.0; }
}
hr{ border-top: 1px solid rgba(20, 25, 40, 0.10) !important; }
</style>
""", unsafe_allow_html=True)

# =========================
# Вопросы (один раз)
# =========================
questions = {
    "Химия": {
        "Вопрос": "Какая формула воды?",
        "Варианты": ["H2O", "CO2", "NaCl", "O2"],
        "Правильный": "H2O",
        "Смысл": "База для медицины, биологии, хим.технологий и экологии."
    },
    "Физика": {
        "Вопрос": "Что измеряется в Ньютонах?",
        "Варианты": ["Сила", "Энергия", "Температура", "Масса"],
        "Правильный": "Сила",
        "Смысл": "Фундамент для инженерии, робототехники и технических специальностей."
    },
    "Математика": {
        "Вопрос": "Сколько будет 2 + 2 * 2?",
        "Варианты": ["6", "8", "4", "10"],
        "Правильный": "6",
        "Смысл": "Нужна для анализа, программирования, финансов и Data Science."
    },
    "Информатика": {
        "Вопрос": "Что такое алгоритм?",
        "Варианты": ["Последовательность действий", "Компьютер", "Цикл", "База данных"],
        "Правильный": "Последовательность действий",
        "Смысл": "Основа IT, разработки, аналитики и автоматизации процессов."
    },
}
feature_order = ["Химия", "Физика", "Математика", "Информатика"]
placeholder = "— выберите вариант —"

# =========================
# SESSION STATE
# =========================
if "show_answers" not in st.session_state:
    st.session_state.show_answers = False

if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None

if "last_results" not in st.session_state:
    st.session_state.last_results = None

# =========================
# Загрузка модели
# =========================
@st.cache_resource
def load_model():
    try:
        return joblib.load("model.pkl")
    except ModuleNotFoundError as e:
        st.error(
            "❌ Не удалось загрузить модель: не найден нужный модуль.\n\n"
            f"Текст ошибки: {e}\n\n"
            "Если модель обучалась в scikit-learn, установите:\n"
            "`python -m pip install scikit-learn`"
        )
        return None
    except FileNotFoundError:
        st.error("❌ Файл `model.pkl` не найден. Положите его рядом с `main.py`.")
        return None
    except Exception as e:
        st.error(f"❌ Не удалось загрузить модель: {e}")
        return None

model = load_model()
if model is None:
    st.stop()

# =========================
# Sidebar
# =========================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1942/1942165.png", width=96)
    st.title("Навигация")
    st.info("Этот тест поможет определить ваше призвание на основе знаний школьных предметов.")
    st.markdown("---")
    st.caption("💡 Подсказка: отвечайте честно — так результат будет точнее.")
    st.caption("🔄 Кнопки сверху помогут сбросить, заполнить случайно и показать ответы.")

# =========================
# Header Card
# =========================
st.markdown("""
<div class="card">
  <div class="badge">🎓 AI-помощник • Профориентация</div>
  <h1>Выбор профессии</h1>
  <div class="small-muted">Пройдите короткий тест — алгоритм подберёт направление, которое вам подходит.</div>
</div>
""", unsafe_allow_html=True)

st.write("")

# =========================
# Имя пользователя
# =========================
user_name = st.text_input("Как вас зовут?", placeholder="Введите ваше имя...")

if not user_name:
    st.warning("Пожалуйста, введите имя для начала теста.")
    st.stop()

st.divider()
st.subheader(f"Привет, {user_name}! Ответь на 4 вопроса:")

# =========================
# Панель кнопок управления
# =========================
colA, colB, colC, colD = st.columns(4)

with colA:
    if st.button("🔄 Сбросить"):
        for s in feature_order:
            st.session_state[s] = placeholder
        st.session_state.last_prediction = None
        st.session_state.last_results = None
        st.rerun()

with colB:
    if st.button("🧹 Начать заново"):
        st.session_state.clear()
        st.rerun()

with colC:
    if st.button("🎲 Случайные ответы"):
        for subject, data in questions.items():
            st.session_state[subject] = random.choice(data["Варианты"])
        st.rerun()

with colD:
    if st.button("📘 Правильные"):
        st.session_state.show_answers = not st.session_state.show_answers

# =========================
# Вопросы (карточки)
# =========================
answers = {}

col1, col2 = st.columns(2)
for i, subject in enumerate(feature_order):
    data = questions[subject]
    target_col = col1 if i % 2 == 0 else col2

    with target_col:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"<div class='badge'>📚 {subject}</div>", unsafe_allow_html=True)

        selected = st.radio(
            data["Вопрос"],
            [placeholder] + data["Варианты"],
            key=subject
        )

        answers[subject] = None if selected == placeholder else selected

        if st.session_state.show_answers:
            st.success(f"✅ Правильный ответ: {data['Правильный']}")
            st.caption(f"Зачем это важно: {data['Смысл']}")

        st.markdown("</div>", unsafe_allow_html=True)

# =========================
# Прогресс заполнения
# =========================
answered_count = sum(1 for v in answers.values() if v is not None)
st.write("")
st.progress(answered_count / len(feature_order), text=f"Заполнено: {answered_count}/{len(feature_order)}")

st.divider()

# =========================
# Кнопка результата + вывод
# =========================
if st.button("🚀 Узнать результат"):
    if any(ans is None for ans in answers.values()):
        st.error("Пожалуйста, ответьте на все вопросы, чтобы ИИ мог сделать прогноз.")
    else:
        with st.spinner("Анализируем ваши ответы..."):
            results = []
            correctness = {}
            for subj in feature_order:
                data = questions[subj]
                is_correct = 1 if answers[subj] == data["Правильный"] else 0
                results.append(is_correct)
                correctness[subj] = is_correct

            X_input = np.array([results])
            prediction = model.predict(X_input)[0]

            st.session_state.last_prediction = prediction
            st.session_state.last_results = correctness

        st.balloons()

# =========================
# Показываем последний результат (если есть)
# =========================
if st.session_state.last_prediction is not None and st.session_state.last_results is not None:
    prediction = st.session_state.last_prediction
    correctness = st.session_state.last_results

    # Счёт и короткая интерпретация
    score = sum(correctness.values())
    if score <= 1:
        level = "Начальный"
        tip = "Сейчас лучше выбрать базовое направление и подтянуть основы. Это нормально — главное начать 🙂"
    elif score == 2:
        level = "Уверенный старт"
        tip = "Хорошая база! Можно развивать сильные предметы и пробовать проекты/курсы."
    elif score == 3:
        level = "Сильный уровень"
        tip = "Отлично! Ваши знания выглядят уверенно — пора выбрать специализацию и прокачивать навыки."
    else:
        level = "Профи-уровень"
        tip = "Очень круто! Можно сразу пробовать олимпиадные задачи, стажировки и серьёзные проекты."

    # Объяснение по предметам
    strong = [s for s, ok in correctness.items() if ok == 1]
    weak = [s for s, ok in correctness.items() if ok == 0]

    if strong:
        strong_text = "✅ Сильные предметы: " + ", ".join(strong)
    else:
        strong_text = "✅ Сильные предметы: пока не выявлены"

    if weak:
        weak_text = "⚠️ Что подтянуть: " + ", ".join(weak)
    else:
        weak_text = "⚠️ Что подтянуть: всё отлично — слабых мест не видно"

    # Генерим объяснение под профессию (простое, но полезное)
    # Если prediction — строка (например, "Программист"), будет идеально.
    # Если prediction — число (0/1/2), просто покажет его как есть.
    explanation_map = {
        "Программист": "Ваши ответы показывают хорошее понимание логики и алгоритмов. Это база для разработки, аналитики и автоматизации.",
        "Инженер": "Вы демонстрируете сильную техническую логику. Инженерные направления любят точность, физику и математику.",
        "Врач": "Вы хорошо справляетесь с базовыми научными вопросами. Медицинские направления требуют системности и интереса к биологии/химии.",
        "Аналитик": "У вас есть склонность к логике и структуре. Аналитика — это про мышление, данные и выводы.",
        "Дизайнер": "Ваш профиль подходит к направлениям, где важны креатив, мышление и умение доводить идею до результата."
    }
    profession_text = str(prediction)
    profession_expl = explanation_map.get(profession_text, "Профессия выбрана моделью на основе ваших ответов. Дальше важно попробовать себя в практике: мини-проекты, курсы, профпробы.")

    st.markdown(f"""
    <div class="result-box">
        <h3>Результат для {user_name}:</h3>
        <p>По вашим ответам лучше всего подходит направление:</p>
        <div class="result-pill">✨ {profession_text}</div>
        <p style="margin-top: 12px;"><b>Уровень:</b> {level} • <b>Баллы:</b> {score}/4</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🧠 Объяснение результата")
    st.write(profession_expl)
    st.info(tip)

    st.markdown("### 📌 Разбор по предметам")
    st.write(strong_text)
    st.write(weak_text)

    if weak:
        st.markdown("### ✅ Что сделать, чтобы улучшить результат (2–3 шага)")
        for w in weak:
            if w == "Математика":
                st.write("- Математика: потренируй порядок действий и задачи на логику (10 минут в день).")
            elif w == "Физика":
                st.write("- Физика: повтори величины и единицы измерения + базовые формулы.")
            elif w == "Химия":
                st.write("- Химия: повтори формулы простых веществ и соединений.")
            elif w == "Информатика":
                st.write("- Информатика: потренируйся объяснять алгоритмы на бытовых примерах и реши 5 задач на логические шаги.")

    # =========================
    # Feedback кнопка/оценка
    # =========================
    st.write("")
    st.markdown("### ⭐ Оцените результат")
    feedback = st.radio(
        "Насколько результат вам подходит?",
        ["😍 Отлично", "🙂 Нормально", "🤔 Не уверен", "❌ Не подходит"],
        horizontal=True,
        key="feedback_rating"
    )
    if feedback:
        st.toast("Спасибо за обратную связь! 🙌")