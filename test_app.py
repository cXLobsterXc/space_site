import pytest
from app import app, db, QuizResult

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert "Изучение Земли и Космоса".encode('utf-8') in response.data

def test_submit_quiz_correct(client):
    response = client.post('/submit_quiz', data={
        'name': 'Иван',
        'surname': 'Иванов',
        'email': 'test@test.ru',
        'q1': '8',
        'q2': 'Юпитер',
        'q3': 'Млечный Путь',
        'q4': 'Объект с огромной гравитацией',
        'q5': 'Меркурий'
    })
    assert response.status_code == 200
    assert "5 из 5".encode('utf-8') in response.data