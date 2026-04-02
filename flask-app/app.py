from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return '<h1>Hello dari AWS Fargate!</h1><p>Deployment berhasil.</p>'

@app.route('/health')
def health():
    return {'status': 'ok'}, 200

if __name__ == '__main__':
    app.run(debug=True)