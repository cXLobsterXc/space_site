from flask import Flask, render_template_string, request
from flask_sqlalchemy import SQLAlchemy
import requests

app = Flask(__name__)

# --- НАСТРОЙКА БАЗЫ ДАННЫХ ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///space_quiz.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Модель для сохранения результатов
class QuizResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)

with app.app_context():
    db.create_all()

# --- HTML (остается прежним, с формой и тестом) ---
HTML_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Космический проект</title>
    <style>
        body { margin: 0; padding: 0; height: 100vh; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: 'Arial', sans-serif; color: white; text-align: center; overflow: hidden; background: black; }
        .video-bg { position: absolute; top: 50%; left: 50%; min-width: 100%; min-height: 100%; width: auto; height: auto; transform: translate(-50%, -50%); z-index: -1; opacity: 0.8; }
        .content { background: rgba(0, 0, 0, 0.6); padding: 40px; border-radius: 20px; box-shadow: 0 0 30px rgba(255, 255, 255, 0.2); backdrop-filter: blur(8px); z-index: 1; max-width: 600px; width: 90%; }
        h1 { margin-bottom: 20px; font-size: 2.5em; text-shadow: 0 0 10px #00bfff; }
        p { font-size: 1.2em; margin-bottom: 20px; line-height: 1.5; }
        button { padding: 15px 40px; font-size: 1.2em; background: #00bfff; color: white; border: none; border-radius: 30px; cursor: pointer; transition: 0.3s; font-weight: bold; box-shadow: 0 0 15px #00bfff; margin-top: 10px; }
        button:hover { background: #008cff; transform: scale(1.05); box-shadow: 0 0 25px #008cff; }
        .modal { display: none; position: fixed; z-index: 10; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.8); justify-content: center; align-items: center; }
        .modal-content { background: rgba(20, 20, 30, 0.95); padding: 30px; border-radius: 15px; border: 2px solid #00bfff; box-shadow: 0 0 20px #00bfff; width: 90%; max-width: 500px; text-align: left; max-height: 85vh; overflow-y: auto; }
        .modal-content h2 { text-align: center; color: #00bfff; margin-top: 0;}
        input[type="text"], input[type="email"] { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #555; border-radius: 5px; background: #222; color: white; box-sizing: border-box; }
        .question { margin-bottom: 20px; } .question p { font-weight: bold; margin-bottom: 10px; font-size: 1.1em; }
        .options label { display: block; background: rgba(255,255,255,0.1); padding: 10px; margin-bottom: 5px; border-radius: 5px; cursor: pointer; transition: 0.2s; }
        .options label:hover { background: rgba(0, 191, 255, 0.3); } .options input { margin-right: 10px; }
        .close-btn { float: right; font-size: 24px; cursor: pointer; color: #ff4d4d; }
        .result-container { display: none; text-align: center; padding: 20px; }
        .result-container h2 { color: #2ecc71; font-size: 2em; }
    </style>
</head>
<body>
    <video autoplay loop muted playsinline class="video-bg"><source src="/static/earth_video.mp4" type="video/mp4"></video>
    
    <div class="content" id="main-screen">
        <h1>🌍 Изучение Земли и Космоса</h1>
        <p>Здравствуйте! Вы попали на научно-образовательный проект. Здесь вы можете проверить свои знания о нашей планете и вселенной.</p>
        <p>Мы предлагаем вам пройти тестирование. Готовы?</p>
        <button onclick="openModal('form-modal')">Начать тест</button>
    </div>

    <!-- Форма сбора данных -->
    <div id="form-modal" class="modal">
        <div class="modal-content">
            <span class="close-btn" onclick="closeModal('form-modal')">&times;</span>
            <h2>Регистрация участника</h2>
            <p style="text-align: center; font-size: 0.9em;">Введите ваши данные, чтобы результаты сохранились.</p>
            <form id="user-form">
                <label>Ваше Имя:</label><input type="text" name="name" id="input-name" required placeholder="Иван">
                <label>Ваша Фамилия:</label><input type="text" name="surname" id="input-surname" required placeholder="Иванов">
                <label>Ваш Email:</label><input type="email" name="email" id="input-email" required placeholder="ivan@mail.ru">
                <button type="button" onclick="startQuiz()" style="width: 100%;">Перейти к вопросам</button>
            </form>
        </div>
    </div>

    <!-- Тест -->
    <div id="quiz-modal" class="modal">
        <div class="modal-content">
            <h2>Космический тест</h2>
            <form action="/submit_quiz" method="POST" id="quiz-form">
                <input type="hidden" name="name" id="hidden-name">
                <input type="hidden" name="surname" id="hidden-surname">
                <input type="hidden" name="email" id="hidden-email">

                <div class="question"><p>1. Сколько планет в Солнечной системе?</p>
                    <div class="options"><label><input type="radio" name="q1" value="8" required> 8</label><label><input type="radio" name="q1" value="9"> 9</label><label><input type="radio" name="q1" value="7"> 7</label></div></div>
                <div class="question"><p>2. Какая планета самая большая?</p>
                    <div class="options"><label><input type="radio" name="q2" value="Сатурн" required> Сатурн</label><label><input type="radio" name="q2" value="Юпитер"> Юпитер</label><label><input type="radio" name="q2" value="Нептун"> Нептун</label></div></div>
                <div class="question"><p>3. Как называется наша галактика?</p>
                    <div class="options"><label><input type="radio" name="q3" value="Андромеда" required> Андромеда</label><label><input type="radio" name="q3" value="Млечный Путь"> Млечный Путь</label><label><input type="radio" name="q3" value="Треугольник"> Треугольник</label></div></div>
                <div class="question"><p>4. Что такое "чёрная дыра"?</p>
                    <div class="options"><label><input type="radio" name="q4" value="Планета" required> Планета без света</label><label><input type="radio" name="q4" value="Звезда"> Звезда, которая погасла</label><label><input type="radio" name="q4" value="Объект с гравитацией"> Объект с огромной гравитацией, из которого не может вырваться свет</label></div></div>
                <div class="question"><p>5. Какая планета ближе всего к Солнцу?</p>
                    <div class="options"><label><input type="radio" name="q5" value="Венера" required> Венера</label><label><input type="radio" name="q5" value="Меркурий"> Меркурий</label><label><input type="radio" name="q5" value="Марс"> Марс</label></div></div>
                <button type="submit" style="width: 100%;">Завершить тест</button>
            </form>
        </div>
    </div>

    <script>
        function openModal(id) { document.getElementById(id).style.display = 'flex'; }
        function closeModal(id) { document.getElementById(id).style.display = 'none'; }
        function startQuiz() {
            let name = document.getElementById('input-name').value;
            let surname = document.getElementById('input-surname').value;
            let email = document.getElementById('input-email').value;
            if (name && surname && email) {
                document.getElementById('hidden-name').value = name;
                document.getElementById('hidden-surname').value = surname;
                document.getElementById('hidden-email').value = email;
                closeModal('form-modal'); openModal('quiz-modal');
            } else { alert("Пожалуйста, заполните все поля!"); }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

# --- ОБРАБОТКА РЕЗУЛЬТАТОВ ТЕСТА ---
@app.route('/submit_quiz', methods=['POST'])
def submit_quiz():
    name = request.form.get('name')
    surname = request.form.get('surname')
    email = request.form.get('email')
    
    # Правильные ответы
    correct_answers = {
        'q1': '8',
        'q2': 'Юпитер',
        'q3': 'Млечный Путь',
        'q4': 'Объект с огромной гравитацией',
        'q5': 'Меркурий'
    }
    
    # Считаем правильные ответы
    score = 0
    for q, correct in correct_answers.items():
        if request.form.get(q) == correct:
            score += 1

    # Сохраняем в базу
    new_result = QuizResult(name=name, surname=surname, email=email, score=score)
    db.session.add(new_result)
    db.session.commit()

    # Отправляем в Telegram (ЗАМЕНИТЕ ЭТИ ДАННЫЕ НА СВОИ!)
    import os
    from dotenv import load_dotenv

    load_dotenv()
    TOKEN = os.getenv('BOT_TOKEN')
    MY_ID = os.getenv('MY_ID')
    
    
    text = f"🚀 Новый тест по космосу!\n\n👤 Имя: {name} {surname}\n📧 Email: {email}\n🏆 Результат: {score} из 5"
    
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": MY_ID, "text": text})
    except Exception as e:
        print("Ошибка отправки в ТГ:", e)

    # Красивая страница благодарности с результатом
    result_page = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head><meta charset="UTF-8"><title>Результат</title>
    <style>
        body {{ background: #000; color: white; text-align: center; font-family: Arial; margin-top: 15%; }}
        h1 {{ color: #00bfff; font-size: 3em; }}
        p {{ font-size: 1.5em; }}
        .score {{ color: #2ecc71; font-size: 2.5em; font-weight: bold; }}
    </style>
    </head>
    <body>
        <h1>🎉 Тест завершен!</h1>
        <p>Ваш результат: <span class="score">{score} из 5</span></p>
        <p>Спасибо, {name}! Данные отправлены администратору.</p>
        <a href="/" style="color: #00bfff; margin-top: 20px; display: inline-block;">Вернуться на главную</a>
    </body>
    </html>
    """
    return result_page

if __name__ == '__main__':
    app.run(debug=True, port=5000)