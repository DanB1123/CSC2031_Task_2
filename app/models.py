from passlib.hash import sha256_crypt
import pyotp
from . import db
from flask_login import UserMixin
from datetime import datetime, timedelta

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    mfa_secret = db.Column(db.String(16), nullable=False, default=pyotp.random_base32())
    failed_logins = db.Column(db.Integer, default=0)
    lockout_until = db.Column(db.DateTime, nullable=True)
    mfa_enabled = db.Column(db.Boolean, default=False)
    def set_password(self, password):
        self.password_hash = sha256_crypt.hash(password)
    def check_password(self, password):
        return sha256_crypt.verify(password, self.password_hash)
    def generate_mfa_code(self):
        return pyotp.TOTP(self.mfa_secret).now()
    def verify_mfa_code(self, code):
        return pyotp.TOTP(self.mfa_secret).verify(code)
