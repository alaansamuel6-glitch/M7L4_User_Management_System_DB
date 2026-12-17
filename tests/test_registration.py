import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

def test_add_existing_user(setup_database):
    """Тест добавления пользователя с существующим логином."""
    result = add_user('testuser', 'other@example.com', 'password123')
    assert result is False

def test_authenticate_user_success(setup_database):
    """Тест успешной аутентификации пользователя."""
    assert authenticate_user('testuser', 'password123') is True

def test_authenticate_user_not_found(setup_database):
    """Тест аутентификации несуществующего пользователя."""
    assert authenticate_user('unknownuser', 'password123') is False

def test_authenticate_user_wrong_password(setup_database):
    """Тест аутентификации пользователя с неправильным паролем."""
    assert authenticate_user('testuser', 'wrongpassword') is False

def test_display_users(setup_database, capsys):
    """Тест отображения списка пользователей."""
    display_users()
    captured = capsys.readouterr()
    assert 'testuser' in captured.out
