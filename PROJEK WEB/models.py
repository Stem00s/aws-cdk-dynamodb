from extension import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False, unique=True)
    email = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(150), nullable=False)
    nama = db.Column(db.String(150), nullable=False)
    jurusan = db.Column(db.String(150), nullable=False)
    nim = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'
    
class Matakuliah(db.Model):
    __tablename__ = 'matakuliah'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    kode_matkul = db.Column(db.String(20), nullable=False)
    matkul = db.Column(db.String(100), nullable=False)
    sks = db.Column(db.Integer, nullable=False)
    nilai = db.Column(db.Float, nullable=False)
