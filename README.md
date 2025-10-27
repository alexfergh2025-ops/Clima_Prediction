# 🌡️ Sistema de Predicción Climática con LSTM

### 🛠️ Funcionalidades Avanzadas

- **🤖 Machine Learning**: Modelo LSTM entrenado para predicciones precisas
- **📱 Responsive Design**: Interfaz adaptativa para todos los dispositivos
- **📋 Exportación**: Descarga de datos en CSV y gráficos en PNG
- **🔄 Tiempo Real**: Actualización automática de predicciones
- **📊 Visualización**: Gráficos interactivos de temperatura, lluvia y humedad
- **🔒 Seguridad**: Autenticación de usuarios con sesiones seguras

---

## 📋 Requisitos del Sistema

### 💻 Prerrequisitos
- **Python**: 3.8 o superior
- **pip**: Gestor de paquetes de Python
- **Entorno Virtual**: Recomendado para aislamiento de dependencias


---

## 🚀 Instalación y Configuración

### 1️⃣ Clonación del Repositorio
```bash
git clone https://github.com/tu-usuario/clima-prediccion.git
cd clima-prediccion
```

### 2️⃣ Configuración del Entorno
```bash
# Crear entorno virtual
python -m venv virtual

# Activar entorno (Windows)
virtual\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3️⃣ Entrenamiento del Modelo
```bash
# Abrir Jupyter Notebook
jupyter notebook

# Ejecutar el entrenamiento
# Abrir train_model.ipynb y ejecutar todas las celdas
# Esto generará los archivos en la carpeta models/
```

### 4️⃣ Ejecución de la Aplicación
```bash
# Iniciar servidor Flask
python app.py

# Acceder a la aplicación
# Abrir navegador en: http://127.0.0.1:5000
```

---

## 📁 Estructura del Proyecto

```
clima_prediccion/
│
├── 📄 clima_chupaca.csv          # Dataset inicial de datos climáticos
├── 🚀 app.py                     # Aplicación principal Flask
├── 🧠 train_model.ipynb          # Notebook de entrenamiento LSTM
├── 📦 requirements.txt           # Dependencias del proyecto
├── 👥 users.db                   # Base de datos SQLite (auto-generada)
│
├── 🤖 models/                    # Modelos de Machine Learning
│   ├── 🏋️ modelo.h5              # Pesos del modelo entrenado
│   ├── 📐 modelo.json            # Arquitectura del modelo
│   └── ⚖️ scaler.pkl             # Scaler para normalización
│
└── 🎨 templates/                 # Plantillas HTML
    ├── 🔐 login.html             # Página de inicio de sesión
    ├── 📝 register.html          # Página de registro
    ├── 📊 dashboard.html         # Panel principal del usuario
    └── 📈 reports.html           # Página de reportes y análisis
```

---

## 💡 Uso de la Aplicación

### 🔑 Primeros Pasos
1. **Registro**: Al acceder por primera vez, serás redirigido al registro
2. **Login**: Usa tus credenciales para iniciar sesión
3. **Carga de Datos**: Importa datos climáticos históricos

### 🌡️ Funcionamiento
1. **Agregar Datos**: Usa el formulario del dashboard para ingresar datos climáticos
2. **Requisito Mínimo**: Se necesitan al menos 7 días de datos para predicciones
3. **Ver Predicciones**: El sistema mostrará la predicción del día siguiente
4. **Análisis**: Accede a reportes detallados con gráficos interactivos

### 📊 Características de Predicción
- **Temperatura**: Predicción de máxima del día siguiente
- **Tendencias**: Indicadores de variación (subiendo, bajando, estable)
- **Condiciones**: Descripción cualitativa del clima esperado

---


## ⚠️ Notas Importantes

### 🗄️ Base de Datos
- **DB Browser**: Descarga recomendada para gestión de SQLite
- **SQLite3**: Instalar para soporte completo de base de datos

### 🔧 Dependencias Adicionales
```bash
# Para soporte completo de SQLite
pip install pysqlite3

# Para visualización avanzada
pip install seaborn plotly
