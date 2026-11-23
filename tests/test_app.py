import unittest, tempfile, os, sys, shutil, sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash
ROOT=Path(__file__).resolve().parents[1]
class AppTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        db=Path(self.temp.name)/'bank.sqlite';shutil.copy2(ROOT/'banking_demo.sqlite',db)
        os.environ['BANK_DB']=str(db);os.environ['BANK_AUTH_DB']=str(Path(self.temp.name)/'auth.sqlite')
        sys.path.insert(0,str(ROOT/'web'))
        if 'app' in sys.modules:del sys.modules['app']
        import app
        self.mod=app;self.client=app.app.test_client()
        with app.auth_connect() as conn:conn.execute('INSERT INTO staff_users(username,password_hash,role) VALUES(?,?,?)',('admin',generate_password_hash('correct-password-123'),'admin'))
    def tearDown(self):self.temp.cleanup()
    def login(self):
        self.client.get('/login')
        with self.client.session_transaction() as s:token=s['csrf_token']
        return self.client.post('/login',data={'csrf_token':token,'username':'admin','password':'correct-password-123'})
    def test_auth_and_sections(self):
        self.assertEqual(self.client.get('/').status_code,302)
        self.assertEqual(self.login().status_code,302)
        self.assertEqual(self.client.get('/data/clients').status_code,200)
        self.assertEqual(self.client.get('/analytics').status_code,200)
    def test_client_create(self):
        self.login()
        with self.client.session_transaction() as s:token=s['csrf_token']
        r=self.client.post('/clients/new',data={'csrf_token':token,'full_name':'Test Client','iin':'123456789012','branch_id':'1'},follow_redirects=True)
        self.assertEqual(r.status_code,200)
        with self.mod.connect() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM clients WHERE iin=?',('123456789012',)).fetchone()[0],1)
    def test_transfer_invalid(self):
        self.login()
        with self.client.session_transaction() as s:token=s['csrf_token']
        with self.mod.connect() as db:before=db.execute('SELECT COUNT(*) FROM transfers').fetchone()[0]
        self.client.post('/transfers/new',data={'csrf_token':token,'source':'1','target':'1','amount':'5'})
        with self.mod.connect() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM transfers').fetchone()[0],before)
if __name__=='__main__':unittest.main()
