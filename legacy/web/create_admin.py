from pathlib import Path
import sys,sqlite3,getpass
from werkzeug.security import generate_password_hash
sys.path.insert(0,str(Path(__file__).resolve().parent))
from app import auth_connect

username=input('Логин администратора: ').strip().lower()
if not username or len(username)>80:raise SystemExit('Некорректный логин')
password=getpass.getpass('Пароль (минимум 12 символов): ')
if len(password)<12:raise SystemExit('Пароль слишком короткий')
with auth_connect() as db:
    try:db.execute('INSERT INTO staff_users(username,password_hash,role) VALUES(?,?,?)',(username,generate_password_hash(password),'admin'));db.commit()
    except sqlite3.IntegrityError:raise SystemExit('Логин уже существует')
print('Администратор создан. Пароль не сохранён открытым текстом.')
