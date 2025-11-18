from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import User, db
from flask_login import login_user, logout_user, login_required, current_user
import logging, time, pyotp

main = Blueprint('main', __name__)
logging.basicConfig(filename='auth.log',level=logging.INFO,format='%(asctime)s - %(levelname)s - %(message)s')

MAX_FAIL=5;CAPTCHA_FAIL=3;LOCKOUT_SECONDS=300
FAILED_ATTEMPTS={}

@main.route('/', methods=['GET','POST'])
def login():
    if request.method=='POST':
        username=request.form.get('username')
        password=request.form.get('password')
        user=User.query.filter_by(username=username).first()
        ip=request.remote_addr
        now=time.time()
        fa=FAILED_ATTEMPTS.get(username,[0,0])
        if user and user.lockout_until and user.lockout_until>time.time(): flash(f'Account locked until {time.ctime(user.lockout_until)}');return render_template('login.html')
        if user and user.check_password(password):
            fa=[0,now];FAILED_ATTEMPTS[username]=fa
            if user.mfa_enabled:
                session['pre_mfa_user']=user.id
                return redirect(url_for('main.mfa'))
            login_user(user)
            flash('Login successful');logging.info(f'Login success {username} IP {ip}');return redirect(url_for('main.dashboard'))
        else:
            fa[0]+=1;fa[1]=now;FAILED_ATTEMPTS[username]=fa
            if fa[0]>=MAX_FAIL and user: user.lockout_until=time.time()+LOCKOUT_SECONDS;db.session.commit();flash(f'Account locked 5 min');logging.warning(f'Lockout {username} IP {ip}')
            elif fa[0]>=CAPTCHA_FAIL: flash('CAPTCHA required');logging.info(f'CAPTCHA triggered {username} IP {ip}')
            flash('Invalid username or password');logging.warning(f'Failed login {username} IP {ip}')
    return render_template('login.html')

@main.route('/mfa',methods=['GET','POST'])
def mfa():
    if 'pre_mfa_user' not in session: return redirect(url_for('main.login'))
    user=User.query.get(session['pre_mfa_user'])
    ip=request.remote_addr
    if request.method=='POST':
        code=request.form.get('code')
        if user.verify_mfa_code(code): login_user(user);session.pop('pre_mfa_user',None);flash('Login successful');logging.info(f'MFA success {user.username} IP {ip}');return redirect(url_for('main.dashboard'))
        else: flash('Invalid MFA code');logging.warning(f'Invalid MFA {user.username} IP {ip}')
    qr_code=user.get_qr() if not user.mfa_enabled else None
    return render_template('login.html',qr_code=qr_code)

@main.route('/dashboard')
@login_required
def dashboard(): return render_template('dashboard.html')

@main.route('/logout')
@login_required
def logout(): ip=request.remote_addr;logging.info(f'Logout {current_user.username} IP {ip}');logout_user();flash('Logged out');return redirect(url_for('main.login'))
