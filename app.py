import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import model_from_json
import joblib
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file, Response, session, flash
import os
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

# --- CONFIGURACIÓN DE LA APLICACIÓN Y BASE DE DATOS ---

app = Flask(__name__)
# Configuración de la base de datos SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Clave secreta para gestionar las sesiones (cámbiala en producción)
app.config['SECRET_KEY'] = 'una_clave_secreta_muy_segura'

# Inicializar la base de datos
db = SQLAlchemy(app)

# --- MODELO DE BASE DE DATOS PARA USUARIOS ---

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

# --- DECORADOR PARA PROTEGER RUTAS ---

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debes iniciar sesión para acceder a esta página.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- FUNCIONES DE AYUDA (Predicción y Reportes) ---

# (Aquí van todas las funciones de ayuda que ya tenías:
# get_temperature_description, get_weather_prediction, etc.)
# ... [Pega aquí todas las funciones de ayuda del app.py anterior] ...

def get_temperature_description(temp_c):
    if temp_c < 10: return "Muy Frío", "🥶"
    elif 10 <= temp_c < 15: return "Frío", "❄️"
    elif 15 <= temp_c < 20: return "Templado", "🌤️"
    elif 20 <= temp_c < 25: return "Cálido", "⛅"
    elif 25 <= temp_c < 30: return "Caluroso", "☀️"
    else: return "Muy Caluroso", "🥵"

def get_weather_prediction(last_days_data):
    recent_data = last_days_data.tail(3)
    avg_humidity = recent_data['humedad_pct'].mean()
    recent_rain = recent_data['lluvia_mm'].sum() > 0.1
    if avg_humidity > 75 and recent_rain: return "Muy probable lluvia", "🌧️"
    elif avg_humidity > 70 or recent_rain: return "Posible lluvia", "🌦️"
    elif avg_humidity > 60: return "Nubosidad y humedad", "☁️"
    else: return "Probablemente seco y soleado", "🌞"

def get_temperature_trend(data):
    if len(data) < 7: return "Insuficientes datos", "📊"
    recent_avg = data['temp_max_c'].tail(3).mean()
    previous_avg = data['temp_max_c'].tail(7).head(3).mean()
    if recent_avg > previous_avg + 1: return "Tendencia al alza", "📈"
    elif recent_avg < previous_avg - 1: return "Tendencia a la baja", "📉"
    else: return "Temperatura estable", "➡️"

def generate_temperature_chart(data):
    plt.figure(figsize=(12, 6))
    plt.plot(data['fecha'], data['temp_max_c'], 'r-', label='Temperatura Máxima')
    plt.plot(data['fecha'], data['temp_min_c'], 'b-', label='Temperatura Mínima')
    plt.fill_between(data['fecha'], data['temp_min_c'], data['temp_max_c'], color='skyblue', alpha=0.3)
    plt.title('Evolución de Temperaturas', fontsize=16); plt.xlabel('Fecha'); plt.ylabel('Temperatura (°C)')
    plt.legend(); plt.grid(True, linestyle='--', alpha=0.7); plt.xticks(rotation=45); plt.tight_layout()
    img = io.BytesIO(); plt.savefig(img, format='png'); img.seek(0); plot_url = base64.b64encode(img.getvalue()).decode('utf-8'); plt.close()
    return plot_url

def generate_rainfall_chart(data):
    fig, ax1 = plt.subplots(figsize=(12, 6))
    color = 'tab:blue'; ax1.set_xlabel('Fecha'); ax1.set_ylabel('Lluvia (mm)', color=color)
    ax1.bar(data['fecha'], data['lluvia_mm'], color=color, alpha=0.7); ax1.tick_params(axis='y', labelcolor=color)
    ax2 = ax1.twinx(); color = 'tab:red'; ax2.set_ylabel('Humedad (%)', color=color)
    ax2.plot(data['fecha'], data['humedad_pct'], color=color, marker='o'); ax2.tick_params(axis='y', labelcolor=color)
    plt.title('Lluvia y Humedad', fontsize=16); plt.xticks(rotation=45); plt.tight_layout()
    img = io.BytesIO(); plt.savefig(img, format='png'); img.seek(0); plot_url = base64.b64encode(img.getvalue()).decode('utf-8'); plt.close()
    return plot_url

def generate_comprehensive_chart(data):
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    ax1.plot(data['fecha'], data['temp_max_c'], 'r-', label='Máxima'); ax1.plot(data['fecha'], data['temp_min_c'], 'b-', label='Mínima')
    ax1.set_title('Temperaturas'); ax1.set_ylabel('°C'); ax1.legend(); ax1.grid(True)
    ax2.bar(data['fecha'], data['lluvia_mm'], color='blue', alpha=0.7); ax2.set_title('Lluvia'); ax2.set_ylabel('mm')
    ax3.plot(data['fecha'], data['humedad_pct'], 'g-'); ax3.set_title('Humedad'); ax3.set_ylabel('%'); ax3.grid(True)
    ax4.plot(data['fecha'], data['viento_kmh'], 'm-'); ax4.set_title('Velocidad del Viento'); ax4.set_ylabel('km/h'); ax4.grid(True)
    for ax in [ax1, ax2, ax3, ax4]:
        for label in ax.get_xticklabels(): label.set_rotation(45); label.set_ha('right')
    plt.tight_layout()
    img = io.BytesIO(); plt.savefig(img, format='png'); img.seek(0); plot_url = base64.b64encode(img.getvalue()).decode('utf-8'); plt.close()
    return plot_url

# --- FUNCIONES DEL MODELO Y DATOS ---

def load_model():
    # ... (código de load_model sin cambios) ...
    json_file = open('models/modelo.json', 'r'); loaded_model_json = json_file.read(); json_file.close()
    model = model_from_json(loaded_model_json); model.load_weights("models/modelo.h5"); scaler = joblib.load('models/scaler.pkl')
    return model, scaler

def predict_next_day(data, model, scaler, sequence_length=7):
    # ... (código de predict_next_day sin cambios) ...
    if len(data) < sequence_length: return None, None, None, None
    last_sequence = data[['temp_max_c', 'temp_min_c', 'humedad_pct', 'viento_kmh', 'lluvia_mm']].tail(sequence_length)
    scaled_sequence = scaler.transform(last_sequence); X_pred = np.reshape(scaled_sequence, (1, sequence_length, 5))
    prediction = model.predict(X_pred); prediction_unscaled = np.zeros((1, 5)); prediction_unscaled[:, 0] = prediction[0, 0]
    prediction_unscaled = scaler.inverse_transform(prediction_unscaled); predicted_temp = prediction_unscaled[0, 0]
    temp_desc, temp_icon = get_temperature_description(predicted_temp); weather_desc, weather_icon = get_weather_prediction(last_sequence)
    return predicted_temp, temp_desc, temp_icon, weather_desc, weather_icon

def load_data():
    if os.path.exists('clima_chupaca.csv'):
        data = pd.read_csv('clima_chupaca.csv', sep=';'); data['fecha'] = pd.to_datetime(data['fecha']); return data
    else: return pd.DataFrame(columns=['fecha', 'temp_max_c', 'temp_min_c', 'humedad_pct', 'viento_kmh', 'lluvia_mm']).astype({'fecha': 'datetime64[ns]'})

def save_data(data):
    data.to_csv('clima_chupaca.csv', sep=';', index=False, date_format='%Y-%m-%d')

# --- RUTAS DE AUTENTICACIÓN ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            flash('¡Has iniciado sesión correctamente!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Nombre de usuario o contraseña incorrectos.', 'danger')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        user_exists = User.query.filter((User.username == username) | (User.email == email)).first()
        if user_exists:
            flash('El nombre de usuario o el correo electrónico ya están en uso.', 'danger')
            return redirect(url_for('register'))
            
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('¡Cuenta creada exitosamente! Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Has cerrado sesión.', 'info')
    return redirect(url_for('login'))

# --- RUTAS PRINCIPALES PROTEGIDAS ---

@app.route('/')
@login_required
def index():
    # ... (código de la ruta index sin cambios, solo añade @login_required) ...
    data = load_data()
    prediction, temp_desc, temp_icon, weather_desc, weather_icon = None, "Insuficiente datos", "🤷", "No se puede predecir", "❓"
    trend_desc, trend_icon = get_temperature_trend(data)
    try:
        model, scaler = load_model()
        prediction, temp_desc, temp_icon, weather_desc, weather_icon = predict_next_day(data, model, scaler)
    except (IOError, FileNotFoundError, Exception) as e: print(f"Error: {e}")
    if len(data) > 0: last_date = data['fecha'].max(); next_date = last_date + timedelta(days=1)
    else: next_date = datetime.now().date()
    data_list = data.to_dict('records')
    for item in data_list: item['fecha'] = item['fecha'].strftime('%Y-%m-%d')
    return render_template('dashboard.html', data=data_list, prediction=prediction, next_date=next_date.strftime('%Y-%m-%d'), temp_desc=temp_desc, temp_icon=temp_icon, weather_desc=weather_desc, weather_icon=weather_icon, trend_desc=trend_desc, trend_icon=trend_icon)

# Añade @login_required a todas las demás rutas de la aplicación
@app.route('/add', methods=['POST'])
@login_required
def add_data():
    # ... (código sin cambios) ...
    fecha_str = request.form['fecha']; temp_max = float(request.form['temp_max']); temp_min = float(request.form['temp_min'])
    humedad = float(request.form['humedad']); viento = float(request.form['viento']); lluvia = float(request.form['lluvia'])
    data = load_data(); fecha_dt = pd.to_datetime(fecha_str)
    new_row_df = pd.DataFrame([{'fecha': fecha_dt, 'temp_max_c': temp_max, 'temp_min_c': temp_min, 'humedad_pct': humedad, 'viento_kmh': viento, 'lluvia_mm': lluvia}])
    data = pd.concat([data, new_row_df], ignore_index=True); data = data.sort_values('fecha'); save_data(data)
    return redirect(url_for('index'))

@app.route('/edit/<int:index>', methods=['POST'])
@login_required
def edit_data(index):
    # ... (código sin cambios) ...
    fecha_str = request.form['fecha']; temp_max = float(request.form['temp_max']); temp_min = float(request.form['temp_min'])
    humedad = float(request.form['humedad']); viento = float(request.form['viento']); lluvia = float(request.form['lluvia'])
    data = load_data(); fecha_dt = pd.to_datetime(fecha_str)
    data.loc[index, 'fecha'] = fecha_dt; data.loc[index, 'temp_max_c'] = temp_max; data.loc[index, 'temp_min_c'] = temp_min
    data.loc[index, 'humedad_pct'] = humedad; data.loc[index, 'viento_kmh'] = viento; data.loc[index, 'lluvia_mm'] = lluvia
    data = data.sort_values('fecha'); save_data(data)
    return redirect(url_for('index'))

@app.route('/delete/<int:index>')
@login_required
def delete_data(index):
    # ... (código sin cambios) ...
    data = load_data(); data = data.drop(index); save_data(data)
    return redirect(url_for('index'))

@app.route('/reports')
@login_required
def reports():
    # ... (código sin cambios) ...
    data = load_data()
    if len(data) == 0: return render_template('reports.html', has_data=False, temp_chart=None, rain_chart=None, comprehensive_chart=None, stats=None)
    temp_chart = generate_temperature_chart(data); rain_chart = generate_rainfall_chart(data); comprehensive_chart = generate_comprehensive_chart(data)
    stats = {'total_days': len(data), 'avg_temp_max': data['temp_max_c'].mean(), 'avg_temp_min': data['temp_min_c'].mean(), 'max_temp': data['temp_max_c'].max(), 'min_temp': data['temp_min_c'].min(), 'max_temp_date': data.loc[data['temp_max_c'].idxmax(), 'fecha'].strftime('%Y-%m-%d'), 'min_temp_date': data.loc[data['temp_min_c'].idxmin(), 'fecha'].strftime('%Y-%m-%d'), 'total_rain': data['lluvia_mm'].sum(), 'avg_humidity': data['humedad_pct'].mean(), 'avg_wind': data['viento_kmh'].mean(), 'rainy_days': len(data[data['lluvia_mm'] > 0]), 'trend_desc': get_temperature_trend(data)[0], 'trend_icon': get_temperature_trend(data)[1]}
    return render_template('reports.html', has_data=True, temp_chart=temp_chart, rain_chart=rain_chart, comprehensive_chart=comprehensive_chart, stats=stats)

@app.route('/download_csv')
@login_required
def download_csv():
    # ... (código sin cambios) ...
    data = load_data(); output = io.StringIO(); data.to_csv(output, sep=';', index=False, date_format='%Y-%m-%d'); output.seek(0)
    mem = io.BytesIO(); mem.write(output.getvalue().encode('utf-8')); mem.seek(0)
    filename = f"clima_chupaca_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return send_file(mem, as_attachment=True, download_name=filename, mimetype='text/csv')

@app.route('/download_chart/<chart_type>')
@login_required
def download_chart(chart_type):
    # ... (código sin cambios) ...
    data = load_data()
    if chart_type == 'temperature': img_data = generate_temperature_chart(data); filename = f"temperaturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    elif chart_type == 'rainfall': img_data = generate_rainfall_chart(data); filename = f"lluvia_humedad_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    elif chart_type == 'comprehensive': img_data = generate_comprehensive_chart(data); filename = f"reporte_completo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    else: return "Tipo de gráfico no válido", 400
    img_bytes = base64.b64decode(img_data); mem = io.BytesIO(); mem.write(img_bytes); mem.seek(0)
    return send_file(mem, as_attachment=True, download_name=filename, mimetype='image/png')

# --- INICIALIZAR LA BASE DE DATOS Y EJECUTAR LA APP ---

if __name__ == '__main__':
    with app.app_context():
        # Crea la base de datos y las tablas si no existen
        db.create_all()
    app.run(debug=True)