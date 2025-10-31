import pandas as pd
from flask import Flask, render_template, request
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'xlsx', 'xls'}

# Crear carpeta de uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def procesar_excel(archivo_path):
    try:
        # Leer el archivo Excel
        df = pd.read_excel(archivo_path)
        
        # Identificar duplicados (todas las columnas iguales)
        duplicados = df.duplicated(keep=False)
        
        # Convertir a lista de diccionarios
        datos = []
        for idx, fila in df.iterrows():
            fila_dict = fila.to_dict()
            fila_dict['es_duplicado'] = duplicados[idx]
            fila_dict['indice'] = idx + 2  # +2 porque Excel empieza en fila 2 (1 es header)
            datos.append(fila_dict)
        
        return datos, df.columns.tolist(), len(datos)
    
    except Exception as e:
        print(f"Error procesando Excel: {e}")
        return [], [], 0

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Cargar Excel</title>
        <style>
            body { font-family: Arial; margin: 40px; }
            .upload-box { border: 2px dashed #ccc; padding: 40px; text-align: center; }
            .btn { background: #2c3e50; color: white; padding: 10px 20px; border: none; cursor: pointer; }
        </style>
    </head>
    <body>
        <h1>📊 Cargar Archivo Excel</h1>
        <div class="upload-box">
            <form action="/procesar" method="post" enctype="multipart/form-data">
                <input type="file" name="archivo" accept=".xlsx,.xls" required>
                <br><br>
                <input type="submit" value="Procesar Excel" class="btn">
            </form>
        </div>
    </body>
    </html>
    '''

@app.route('/procesar', methods=['POST'])
def procesar():
    if 'archivo' not in request.files:
        return "No se seleccionó archivo"
    
    archivo = request.files['archivo']
    
    if archivo.filename == '':
        return "No se seleccionó archivo"
    
    if archivo and allowed_file(archivo.filename):
        filename = secure_filename(archivo.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        archivo.save(filepath)
        
        datos, columnas, total_registros = procesar_excel(filepath)
        
        # Limpiar archivo temporal
        os.remove(filepath)
        
        return render_template('reporte.html', 
                             datos=datos, 
                             columnas=columnas,
                             total_registros=total_registros,
                             nombre_archivo=filename)
    
    return "Tipo de archivo no permitido. Solo .xlsx y .xls"

if __name__ == '__main__':
    app.run(debug=True)