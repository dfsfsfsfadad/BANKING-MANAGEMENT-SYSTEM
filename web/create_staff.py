from pathlib import Path
import sys,sqlite3,getpass
from werkzeug.security import generate_password_hash
sys.path.insert(0,str(Path(__file__).resolve().parent))
from app import auth_connect
username=input('Логин сотрудника: ').strip().lower()
password=getpass.getpass('Пароль (минимум 12 символов): ')
if not username or len(password)<12:raise SystemExit('Некорректные данные')
with auth_connect() as db:
    try:db.execute('INSERT INTO staff_users(username,password_hash,role) VALUES(?,?,?)',(username,generate_password_hash(password),'staff'));db.commit()
    except sqlite3.IntegrityError:raise SystemExit('Логин уже существует')
print('Сотрудник создан (доступ только на просмотр).')
