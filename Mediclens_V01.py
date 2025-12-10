# ---------------------------------------------------------
# Proyecto: MedicLens PRO (Visión Artificial + Voz)
# Integrantes: Ulises y Andrea
# Materia: Introduccion a la inteligencia artificial
# ---------------------------------------------------------

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk # Ayuda a mostrar el video en la ventana
import cv2      # OpenCV: La librería de la cámara
import pyttsx3  # La voz

# --- 1. CONFIGURACIÓN ---
# Variables para controlar la cámara
camara = None
camara_encendida = False

# Mensaje de seguridad ético
aviso = ". RECORDATORIO: Prototipo escolar. Consulta a un médico real."

# Base de datos (Cerebro)
medicinas = {
    "aspirina": "Detectado Aspirina. Sirve para dolor y fiebre. Dosis: una cada 8 horas." + aviso,
    "jarabe": "Detectado Jarabe para tos. Tomar 10 mililitros cada 12 horas." + aviso,
    "vitaminas": "Detectado Multivitamínico. Tomar una en el desayuno." + aviso,
    "ibuprofeno": "Detectado Ibuprofeno. Antiinflamatorio. Tomar con comida." + aviso,
    "paracetamol": "Detectado Paracetamol. Para dolor leve. Máximo 4 gramos al día." + aviso,
    "pregabalina": "Detectado Pregabalina. Puede causar sueño. Dosis: una cada 12 horas." + aviso
}

# --- 2. FUNCIONES DE CÁMARA ---

def iniciar_escaner():
    global camara, camara_encendida
    if not camara_encendida:
        # El número 0 suele ser la webcam principal
        camara = cv2.VideoCapture(0)
        camara_encendida = True
        boton_camara.config(text="Cámara Activa", bg="orange", state="disabled")
        boton_capturar.config(state="normal", bg="#2196F3") # Activa botón azul
        ver_video() # Llama a la función que refresca la imagen

def ver_video():
    # Esta función se repite muchas veces por segundo
    global camara_encendida
    if camara_encendida and camara.isOpened():
        ret, cuadro = camara.read()
        if ret:
            # OpenCV usa colores BGR, hay que cambiar a RGB para la ventana
            cuadro = cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB)
            # Ajustamos tamaño para que quepa bien
            cuadro = cv2.resize(cuadro, (400, 300))
            
            # Convertimos imagen para Tkinter
            img = ImageTk.PhotoImage(image=Image.fromarray(cuadro))
            
            etiqueta_video.img = img # Guardamos referencia
            etiqueta_video.config(image=img)
            
            # Volver a llamarse a sí misma en 10 milisegundos (video fluido)
            etiqueta_video.after(10, ver_video)

def capturar_foto():
    global camara_encendida, camara
    # Congelamos la imagen "apagando" la actualización
    camara_encendida = False
    if camara:
        camara.release() # Soltamos la cámara
    
    boton_camara.config(text="1. Iniciar Escáner", bg="#FF5722", state="normal")
    boton_capturar.config(state="disabled", bg="gray")
    
    # Habilitamos la caja para confirmar el nombre
    caja_texto.config(state="normal")
    caja_texto.focus() # Pone el cursor listo para escribir
    etiqueta_resultado.config(text="IMAGEN CAPTURADA. Por favor, escribe el nombre detectado abajo ↓", fg="blue")

# --- 3. FUNCIONES DE ANÁLISIS ---

def analizar():
    nombre = caja_texto.get().lower().strip()
    
    if nombre == "":
        messagebox.showwarning("Error", "Escribe el nombre del medicamento.")
        return

    # Voz
    voz = pyttsx3.init()
    voz.setProperty('rate', 140)

    if nombre in medicinas:
        info = medicinas[nombre]
        etiqueta_resultado.config(text=info, fg="#006400") # Verde
        
        voz.say(info)
        voz.runAndWait()
        voz.stop()
        
        # Limpieza
        caja_texto.delete(0, tk.END)
        caja_texto.config(state="disabled") # Bloqueamos hasta nueva foto
    else:
        error = "Medicamento no reconocido. Consulta a un médico."
        etiqueta_resultado.config(text=error, fg="red")
        
        voz.say(error)
        voz.runAndWait()
        voz.stop()

# --- 4. DISEÑO DE PANTALLA ---

pantalla = tk.Tk()
pantalla.title("MedicLens PRO - Ulises y Andrea")
pantalla.geometry("600x750")
pantalla.configure(bg="#f0f0f0")

tk.Label(pantalla, text="MedicLens AI", font=("Arial", 22, "bold"), bg="#f0f0f0").pack(pady=10)

# Marco negro para el video
marco_negro = tk.Frame(pantalla, bg="black", width=400, height=300)
marco_negro.pack(pady=5)
etiqueta_video = tk.Label(marco_negro, bg="black")
etiqueta_video.pack()

# Botones de Cámara
frame_botones = tk.Frame(pantalla, bg="#f0f0f0")
frame_botones.pack(pady=5)

boton_camara = tk.Button(frame_botones, text="1. Iniciar Escáner", command=iniciar_escaner,
                         font=("Arial", 11, "bold"), bg="#FF5722", fg="white", width=15)
boton_camara.pack(side=tk.LEFT, padx=10)

boton_capturar = tk.Button(frame_botones, text="2. CAPTURAR", command=capturar_foto,
                           font=("Arial", 11, "bold"), bg="gray", fg="white", width=15, state="disabled")
boton_capturar.pack(side=tk.LEFT, padx=10)

# Área de confirmación
tk.Label(pantalla, text="Confirmación del medicamento:", bg="#f0f0f0", font=("Arial", 11)).pack(pady=(20,5))
caja_texto = tk.Entry(pantalla, font=("Arial", 14), width=30, state="disabled")
caja_texto.pack(pady=5)

boton_analizar = tk.Button(pantalla, text="3. PROCESAR Y ESCUCHAR", command=analizar, 
          font=("Arial", 12, "bold"), bg="#4CAF50", fg="white", height=2)
boton_analizar.pack(pady=10)

etiqueta_resultado = tk.Label(pantalla, text="Instrucciones: Presiona 'Iniciar Escáner' y muestra el producto.", 
                              font=("Arial", 11), bg="white", width=60, height=4, wraplength=450, relief="sunken")
etiqueta_resultado.pack(pady=10)

# Asegurar que la cámara se apague al cerrar la ventana
def cerrar():
    global camara
    if camara: camara.release()
    pantalla.destroy()

pantalla.protocol("WM_DELETE_WINDOW", cerrar)
pantalla.mainloop()
