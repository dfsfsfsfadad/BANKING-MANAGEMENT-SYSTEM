from services.audit import log_action
from services.ip_tracker import init_security_db, log_login, get_login_history
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from pathlib import Path
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
import sqlite3, os, secrets, re, time

BASE = Path(__file__).resolve().parent.parent
DB = Path(os.environ.get('BANK_DB', str(BASE / 'banking_demo.sqlite')))
AUTH_DB = Path(os.environ.get('BANK_AUTH_DB', str(BASE / 'staff_auth.sqlite')))
app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
LOGIN_ATTEMPTS = {}
init_security_db(AUTH_DB)

SECTIONS = {
 'clients': ('Клиенты', 'SELECT client_id, full_name, phone, email, registered_at FROM clients ORDER BY client_id DESC'),
 'accounts': ('Счета', '''SELECT a.account_id, c.full_name AS client, a.iban, a.balance, cur.code AS currency, a.status FROM accounts a JOIN clients c ON c.client_id=a.client_id JOIN currencies cur ON cur.currency_id=a.currency_id ORDER BY a.account_id DESC'''),
 'cards': ('Карты', 'SELECT card_id, account_id, last4, card_type, issued_at, expires_at, status FROM cards ORDER BY card_id DESC'),
 'transactions': ('Транзакции', '''SELECT t.transaction_id, a.iban, ty.name AS type, t.amount, t.occurred_at, t.description FROM transactions t JOIN accounts a ON a.account_id=t.account_id JOIN transaction_types ty ON ty.transaction_type_id=t.transaction_type_id ORDER BY t.transaction_id DESC'''),
 'transfers': ('Переводы', '''SELECT t.transfer_id, a.iban AS sender, b.iban AS receiver, t.amount, cur.code AS currency, t.created_at, t.status FROM transfers t JOIN accounts a ON a.account_id=t.from_account_id JOIN accounts b ON b.account_id=t.to_account_id JOIN currencies cur ON cur.currency_id=t.currency_id ORDER BY t.transfer_id DESC'''),
 'loans': ('Кредиты', '''SELECT l.loan_id, c.full_name AS client, l.principal, l.annual_rate, l.due_date, l.status FROM loans l JOIN clients c ON c.client_id=l.client_id ORDER BY l.loan_id DESC'''),
 'deposits': ('Депозиты', '''SELECT d.deposit_id, c.full_name AS client, d.principal, dt.name AS deposit_type, d.maturity_date, d.status FROM deposits d JOIN clients c ON c.client_id=d.client_id JOIN deposit_types dt ON dt.deposit_type_id=d.deposit_type_id ORDER BY d.deposit_id DESC'''),
 'branches': ('Филиалы', 'SELECT branch_id, name, city, address FROM branches ORDER BY branch_id'),
 'payments': ('Платежи', 'SELECT payment_id, account_id, payee, category, amount, paid_at, status FROM payments ORDER BY payment_id DESC')
}

def connect():
    db=sqlite3.connect(str(DB),timeout=15)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA busy_timeout=15000')
    return db

def auth_connect():
    db=sqlite3.connect(str(AUTH_DB)); db.row_factory=sqlite3.Row; return db

def setup_auth():
    with auth_connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS staff_users (id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','staff')), active INTEGER NOT NULL DEFAULT 1)''')

setup_auth()

@app.context_processor
def globals_for_templates():
    return dict(current_user=session.get('username'),current_role=session.get('role'),csrf_token=session.get('csrf_token'))

@app.before_request
def csrf_guard():
    if request.method in ('POST','PUT','PATCH','DELETE'):
        if not session.get('csrf_token') or not secrets.compare_digest(request.form.get('csrf_token',''),session['csrf_token']):
            abort(400, 'CSRF validation failed')

def login_required(fn):
    @wraps(fn)
    def inner(*args,**kwargs):
        if 'user_id' not in session:return redirect(url_for('login',next=request.path))
        return fn(*args,**kwargs)
    return inner

def admin_required(fn):
    @wraps(fn)
    @login_required
    def inner(*args,**kwargs):
        if session.get('role')!='admin':abort(403)
        return fn(*args,**kwargs)
    return inner

@app.route('/login',methods=['GET','POST'])
def login():
    if 'user_id' in session:return redirect(url_for('home'))
    session.setdefault('csrf_token',secrets.token_hex(24))
    if request.method=='POST':
        name=request.form.get('username','').strip().lower()[:80]
        key=request.remote_addr or 'local'; now=time.monotonic()
        attempts=[t for t in LOGIN_ATTEMPTS.get(key,[]) if now-t<300]
        if len(attempts)>=10:
            flash('Слишком много попыток. Повторите через 5 минут.','error')
            return render_template('login.html'),429
        with auth_connect() as db:
            user=db.execute('SELECT * FROM staff_users WHERE username=? AND active=1',(name,)).fetchone()
        if user and check_password_hash(user['password_hash'],request.form.get('password','')):
            log_login(
                AUTH_DB, name, request.remote_addr or 'unknown',
                request.headers.get('User-Agent', ''), 'SUCCESS'
            )
            LOGIN_ATTEMPTS.pop(key,None)
            session.clear();session.update(user_id=user['id'],username=user['username'],role=user['role'],csrf_token=secrets.token_hex(24))
            return redirect(url_for('home'))
        log_login(
            AUTH_DB, name or "unknown",
            request.remote_addr or "unknown",
            request.headers.get("User-Agent", ""),
            "FAILED"
        )
        attempts.append(now);LOGIN_ATTEMPTS[key]=attempts
        flash('Неверный логин или пароль','error')
    return render_template('login.html')

@app.post('/logout')
@login_required
def logout():
    username = session.get('username')
    user_id = session.get('user_id')

    try:
        if username and user_id is not None:
            with connect() as db:
                log_action(
                    db,
                    username,
                    'LOGOUT',
                    'STAFF_USER',
                    user_id
                )
                db.commit()
    except sqlite3.Error:
        app.logger.exception('Failed to record logout audit')

    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    # DASHBOARD_V3
    from datetime import datetime, timedelta, timezone

    with connect() as db:
        counts = {
            t: db.execute(
                f'SELECT COUNT(*) FROM {t}'
            ).fetchone()[0]
            for t in (
                'clients', 'accounts', 'transactions',
                'transfers', 'loans', 'deposits'
            )
        }

        balances = [
            dict(r) for r in db.execute("""
                SELECT c.code,
                       COUNT(*) AS accounts,
                       ROUND(SUM(a.balance), 2) AS total
                FROM accounts a
                JOIN currencies c
                  ON c.currency_id = a.currency_id
                GROUP BY c.code
                ORDER BY c.code
            """)
        ]

        latest = [
            dict(r) for r in db.execute(
                SECTIONS['transactions'][1] + ' LIMIT 8'
            )
        ]

        account_status = [
            dict(r) for r in db.execute("""
                SELECT COALESCE(status, 'UNKNOWN') AS name,
                       COUNT(*) AS total
                FROM accounts
                GROUP BY status
                ORDER BY total DESC
            """)
        ]

        currency_distribution = [
            {
                'name': row['code'],
                'value': row['accounts']
            }
            for row in balances
        ]

        daily_rows = db.execute("""
            SELECT substr(occurred_at, 1, 10) AS day,
                   COUNT(*) AS operations,
                   ROUND(SUM(ABS(amount)), 2) AS volume
            FROM transactions
            WHERE occurred_at >= date('now', '-29 days')
            GROUP BY substr(occurred_at, 1, 10)
            ORDER BY day
        """).fetchall()

        daily_lookup = {
            row['day']: {
                'operations': row['operations'],
                'volume': row['volume'] or 0
            }
            for row in daily_rows
        }

        today = datetime.now(timezone.utc).date()

        daily_activity = []
        for offset in range(29, -1, -1):
            day = (today - timedelta(days=offset)).isoformat()
            values = daily_lookup.get(day, {})
            daily_activity.append({
                'day': day,
                'operations': values.get('operations', 0),
                'volume': values.get('volume', 0)
            })

        recent_transfers = [
            dict(r) for r in db.execute("""
                SELECT t.transfer_id,
                       t.amount,
                       t.status,
                       t.created_at,
                       c.code AS currency
                FROM transfers t
                LEFT JOIN currencies c
                  ON c.currency_id = t.currency_id
                ORDER BY t.transfer_id DESC
                LIMIT 5
            """)
        ]

    # DASHBOARD_ACTIVITY_V5
    from datetime import date, timedelta

    with connect() as db:
        latest_date = db.execute("""
            SELECT MAX(substr(occurred_at, 1, 10))
            FROM transactions
        """).fetchone()[0]

        end_date = date.today()

        if latest_date:
            try:
                last_transaction = date.fromisoformat(latest_date)
                end_date = max(end_date, last_transaction)
            except ValueError:
                pass

        start_date = end_date - timedelta(days=89)

        rows = db.execute("""
            SELECT
                substr(t.occurred_at, 1, 10) AS day,
                c.code AS currency,
                COUNT(*) AS operations,
                ROUND(SUM(ABS(t.amount)), 2) AS volume
            FROM transactions t
            JOIN accounts a
              ON a.account_id = t.account_id
            JOIN currencies c
              ON c.currency_id = a.currency_id
            WHERE substr(t.occurred_at, 1, 10) BETWEEN ? AND ?
            GROUP BY
                substr(t.occurred_at, 1, 10),
                c.code
            ORDER BY day, currency
        """, (
            start_date.isoformat(),
            end_date.isoformat()
        )).fetchall()

    activity_90 = [
        {
            "day": row["day"],
            "currency": row["currency"],
            "operations": row["operations"],
            "volume": row["volume"] or 0
        }
        for row in rows
    ]

    return render_template(
        'home.html',
        counts=counts,
        balances=balances,
        latest=latest,
        account_status=account_status,
        currency_distribution=currency_distribution,
        daily_activity=daily_activity,
        recent_transfers=recent_transfers,
        activity_90=activity_90,
        active='home'
    )

@app.route('/data/<section>')
@login_required
def data(section):
    if section not in SECTIONS:abort(404)
    title,sql=SECTIONS[section];q=request.args.get('q','').strip().lower()[:80]
    with connect() as db:rows=[dict(r) for r in db.execute(sql+' LIMIT 500')]
    if q:rows=[r for r in rows if any(q in str(v).lower() for v in r.values())]
    return render_template('data.html',title=title,section=section,rows=rows,columns=list(rows[0]) if rows else [],q=q,active=section)

@app.route('/analytics')
@login_required
def analytics():
    with connect() as db:
        branches=[dict(r) for r in db.execute('''SELECT b.name,COUNT(DISTINCT c.client_id) clients,COUNT(DISTINCT a.account_id) accounts FROM branches b LEFT JOIN clients c ON c.branch_id=b.branch_id LEFT JOIN accounts a ON a.branch_id=b.branch_id GROUP BY b.branch_id ORDER BY accounts DESC''')]
        loans=[dict(r) for r in db.execute('SELECT status,COUNT(*) count,ROUND(SUM(principal),2) principal FROM loans GROUP BY status')]
        monthly=[dict(r) for r in db.execute('''SELECT SUBSTR(occurred_at,1,7) month,COUNT(*) count,ROUND(SUM(amount),2) amount FROM transactions GROUP BY SUBSTR(occurred_at,1,7) ORDER BY month DESC LIMIT 12''')]
        transfer_stats=[dict(r) for r in db.execute('''SELECT c.code currency,COUNT(*) count,ROUND(SUM(t.amount),2) total FROM transfers t JOIN currencies c ON c.currency_id=t.currency_id WHERE t.status='COMPLETED' GROUP BY c.code''')]
    return render_template('analytics.html',branches=branches,loans=loans,monthly=monthly,transfer_stats=transfer_stats,active='analytics')

def validate_client(form):
    name=form.get('full_name','').strip();iin=form.get('iin','').strip();phone=form.get('phone','').strip() or None;email=form.get('email','').strip() or None
    if not 2<=len(name)<=120:raise ValueError('Имя должно содержать от 2 до 120 символов')
    if not re.fullmatch(r'\d{12}',iin):raise ValueError('ИИН должен состоять из 12 цифр (только учебные данные)')
    if email and (len(email)>160 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email)):raise ValueError('Неверный email')
    if phone and len(phone)>30:raise ValueError('Телефон слишком длинный')
    try:branch=int(form.get('branch_id',''))
    except ValueError:raise ValueError('Выберите филиал')
    return name,iin,phone,email,branch

@app.route('/clients/new',methods=['GET','POST'])
@admin_required
def client_new():
    with connect() as db:
        branches=[dict(r) for r in db.execute('SELECT branch_id,name FROM branches ORDER BY name')]
        if request.method=='POST':
            try:
                name,iin,phone,email,branch=validate_client(request.form)
                db.execute('INSERT INTO clients(full_name,iin,phone,email,registered_at,branch_id) VALUES(?,?,?,?,?,?)',(name,iin,phone,email,datetime.now(timezone.utc).isoformat(timespec='seconds'),branch));log_action(
                    db,
                    session.get('username', 'unknown'),
                    'CLIENT_CREATE',
                    'CLIENT',
                    db.execute('SELECT last_insert_rowid()').fetchone()[0]
                )
                db.commit()
                flash('Клиент добавлен','success');return redirect(url_for('data',section='clients'))
            except (ValueError,sqlite3.IntegrityError) as e:flash(f'Ошибка: {e}','error')
    return render_template('client_form.html',client=None,branches=branches,active='clients')

@app.route('/clients/<int:client_id>/edit',methods=['GET','POST'])
@admin_required
def client_edit(client_id):
    with connect() as db:
        client=db.execute('SELECT * FROM clients WHERE client_id=?',(client_id,)).fetchone()
        if not client:abort(404)
        branches=[dict(r) for r in db.execute('SELECT branch_id,name FROM branches ORDER BY name')]
        if request.method=='POST':
            try:
                name,iin,phone,email,branch=validate_client(request.form)
                db.execute('UPDATE clients SET full_name=?,iin=?,phone=?,email=?,branch_id=? WHERE client_id=?',(name,iin,phone,email,branch,client_id))
                log_action(
                    db,
                    session.get('username', 'unknown'),
                    'CLIENT_UPDATE',
                    'CLIENT',
                    client_id
                )
                db.commit()
                flash('Клиент обновлён','success');return redirect(url_for('data',section='clients'))
            except (ValueError,sqlite3.IntegrityError) as e:flash(f'Ошибка: {e}','error')
    return render_template('client_form.html',client=client,branches=branches,active='clients')

@app.post('/clients/<int:client_id>/delete')
@admin_required
def client_delete(client_id):
    try:
        with connect() as db:
            result = db.execute(
                'DELETE FROM clients WHERE client_id=?',
                (client_id,)
            )
            if result.rowcount > 0:
                log_action(
                    db,
                    session.get('username', 'unknown'),
                    'CLIENT_DELETE',
                    'CLIENT',
                    client_id
                )
            db.commit()
        flash('Клиент удалён, если существовал и не имел связанных записей','success')
    except sqlite3.IntegrityError:
        flash('Нельзя удалить клиента со счетами, кредитами или депозитами','error')
    return redirect(url_for('data',section='clients'))

@app.route('/transfers/new',methods=['GET','POST'])
@admin_required
def transfer_new():
    with connect() as db:accounts=[dict(r) for r in db.execute('''SELECT a.account_id,a.iban,a.balance,c.code currency,c.full_name client FROM accounts a JOIN clients c ON c.client_id=a.client_id JOIN currencies cur ON cur.currency_id=a.currency_id JOIN (SELECT 1) x ON 1=1 WHERE a.status='ACTIVE' ORDER BY a.account_id'''.replace('c.code currency','cur.code currency'))]
    if request.method=='POST':
        try:
            source=int(request.form.get('source',''));target=int(request.form.get('target',''))
            amount=Decimal(request.form.get('amount',''))
            if not amount.is_finite() or amount<=0 or amount.as_tuple().exponent < -2:raise ValueError('Введите положительную сумму с точностью до 2 знаков')
            cents=int(amount*100)
            if cents>100_000_000_00:raise ValueError('Сумма превышает учебный лимит')
            if source==target:raise ValueError('Нужны разные счета')
            now=datetime.now(timezone.utc).isoformat(timespec='seconds');ref=secrets.token_hex(12)
            with connect() as db:
                db.execute('BEGIN IMMEDIATE')
                rows=db.execute('SELECT account_id,balance,currency_id,status FROM accounts WHERE account_id IN (?,?)',(source,target)).fetchall()
                byid={r['account_id']:r for r in rows}
                if len(byid)!=2:raise ValueError('Счёт не найден')
                a,b=byid[source],byid[target]
                if a['status']!='ACTIVE' or b['status']!='ACTIVE':raise ValueError('Один из счетов неактивен')
                if a['currency_id']!=b['currency_id']:raise ValueError('Валюты счетов должны совпадать')
                if int(Decimal(str(a['balance']))*100)<cents:raise ValueError('Недостаточно средств')
                amt=float(Decimal(cents)/100)
                db.execute('UPDATE accounts SET balance=ROUND(balance-?,2) WHERE account_id=?',(amt,source))
                db.execute('UPDATE accounts SET balance=ROUND(balance+?,2) WHERE account_id=?',(amt,target))
                transfer_cursor = db.execute('INSERT INTO transfers(from_account_id,to_account_id,amount,currency_id,created_at,status) VALUES(?,?,?,?,?,?)',(source,target,amt,a['currency_id'],now,'COMPLETED'))
                transfer_id = transfer_cursor.lastrowid
                db.execute('INSERT INTO transactions(account_id,transaction_type_id,amount,occurred_at,description,reference) VALUES(?,?,?,?,?,?)',(source,3,amt,now,'Учебный перевод: списание',ref+'-OUT'))
                db.execute('INSERT INTO transactions(account_id,transaction_type_id,amount,occurred_at,description,reference) VALUES(?,?,?,?,?,?)',(target,3,amt,now,'Учебный перевод: зачисление',ref+'-IN'))
                log_action(db, session.get('username', 'unknown'), 'TRANSFER_CREATE', 'TRANSFER', transfer_id)
                db.commit()
            flash('Учебный перевод выполнен атомарно','success');return redirect(url_for('data',section='transfers'))
        except (ValueError,InvalidOperation,sqlite3.Error) as e:flash(f'Перевод отклонён: {e}','error')
    return render_template('transfer_form.html',accounts=accounts,active='transfers')

@app.errorhandler(sqlite3.Error)
def db_error(error):
    app.logger.exception('SQLite error')
    return 'Ошибка базы данных. Подробности в журнале сервера.',500

@app.route('/security')
@admin_required
def security():
    # IP_TRACKER_FILTERS_V1
    from datetime import date

    username = request.args.get("username", "")[:80].strip()
    ip = request.args.get("ip", "")[:100].strip()
    status = request.args.get("status", "").upper()

    if status not in ("SUCCESS", "FAILED"):
        status = ""

    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    def valid_date(value):
        if not value:
            return ""
        try:
            date.fromisoformat(value)
            return value
        except ValueError:
            return ""

    date_from = valid_date(date_from)
    date_to = valid_date(date_to)

    history = get_login_history(
        AUTH_DB,
        username=username,
        ip=ip,
        status=status,
        date_from=date_from,
        date_to=date_to,
        limit=500
    )

    return render_template(
        'security.html',
        history=history,
        current_ip=request.remote_addr or 'unknown',
        filters={
            "username": username,
            "ip": ip,
            "status": status,
            "date_from": date_from,
            "date_to": date_to
        },
        active='security'
    )


@app.route('/finance')
@login_required
def finance_dashboard():
    from services.finance import get_finance_stats
    with connect() as db:
        stats = get_finance_stats(db)
    return render_template(
        'finance.html',
        stats=stats,
        active='finance'
    )


@app.route("/market")
@login_required
def market_dashboard():
    from services.market import get_market_data
    return render_template(
        "market.html",
        stocks=get_market_data(),
        active="market"
    )




@app.route('/activity')
@admin_required
def activity_dashboard():
    from services.activity import get_activity_stats
    stats = get_activity_stats(AUTH_DB)
    return render_template(
        'activity.html',
        stats=stats,
        active='activity'
    )


@app.get('/export/excel')
@admin_required
def export_excel():
    from flask import send_file
    from services.finance import get_finance_stats
    from services.activity import get_activity_stats
    from services.excel_export import create_excel_report

    with connect() as db:
        finance = get_finance_stats(db)

    activity = get_activity_stats(AUTH_DB)
    output = create_excel_report(finance, activity)

    filename = (
        "bankflow_report_"
        + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        + ".xlsx"
    )

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )


# AUDIT_PAGE_V1
@app.route('/audit')
@admin_required
def audit_page():
    from services.audit import get_audit_logs
    from datetime import datetime
    from zoneinfo import ZoneInfo

    username = request.args.get('username', '').strip()[:80]
    action = request.args.get('action', '').strip()[:60]

    allowed_actions = (
        'CLIENT_CREATE',
        'CLIENT_UPDATE',
        'CLIENT_DELETE',
        'TRANSFER_CREATE',
        'LOGOUT'
    )

    if action not in allowed_actions:
        action = ''

    with connect() as db:
        records = get_audit_logs(
            db,
            username=username,
            action=action,
            limit=300
        )

    for record in records:
        try:
            utc_time = datetime.fromisoformat(record['created_at'])
            record['local_time'] = utc_time.astimezone(
                ZoneInfo('Asia/Almaty')
            ).strftime('%d.%m.%Y %H:%M:%S')
        except (ValueError, TypeError):
            record['local_time'] = record['created_at']

    return render_template(
        'audit.html',
        records=records,
        actions=allowed_actions,
        filters={
            'username': username,
            'action': action
        },
        active='audit'
    )

if __name__=='__main__':
    app.run(host='127.0.0.1',port=5000,debug=False)

# AUDIT_CLIENT_CREATE_V1

# AUDIT_CLIENT_UPDATE_V1

# AUDIT_CLIENT_DELETE_V1

# AUDIT_TRANSFER_CREATE_V2

# AUDIT_LOGOUT_V1
