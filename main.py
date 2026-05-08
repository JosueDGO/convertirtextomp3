import customtkinter as ctk
from tkinterdnd2 import *
from tkinter import filedialog, messagebox

import asyncio
import edge_tts
import threading
import os

from converters import obtener_texto
from voices import VOICES


# =========================================
# CONFIG
# =========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = TkinterDnD.Tk()

app.title("Lector Audio IA")

# TAMAÑO CORREGIDO
app.geometry("900x820")

app.resizable(False, False)


# =========================================
# VARIABLES
# =========================================

archivos = []

cancelar_conversion = False

carpeta_salida = ""

voz_var = ctk.StringVar(
    value=list(VOICES.keys())[0]
)

file_widgets = {}


# =========================================
# CREAR ITEM VISUAL
# =========================================

def crear_item_archivo(ruta):

    nombre = os.path.basename(ruta)

    item = ctk.CTkFrame(
        scroll_frame
    )

    item.pack(
        fill="x",
        pady=8,
        padx=5
    )

    label = ctk.CTkLabel(
        item,
        text=nombre,
        anchor="w",
        font=("Arial", 14)
    )

    label.pack(
        anchor="w",
        padx=10,
        pady=(8, 2)
    )

    progreso_individual = ctk.CTkProgressBar(
        item,
        width=420
    )

    progreso_individual.pack(
        side="left",
        padx=10,
        pady=10
    )

    progreso_individual.set(0)

    estado_individual = ctk.CTkLabel(
        item,
        text="Esperando",
        width=100
    )

    estado_individual.pack(
        side="left",
        padx=5
    )

    cancelar_individual = ctk.CTkButton(
        item,
        text="Cancelar",
        width=100,
        fg_color="#8B0000",
        hover_color="#AA0000"
    )

    cancelar_individual.pack(
        side="right",
        padx=10
    )

    file_widgets[ruta] = {

        "frame": item,
        "label": label,
        "progress": progreso_individual,
        "status": estado_individual,
        "cancel_btn": cancelar_individual,
        "cancelled": False

    }

    cancelar_individual.configure(
        command=lambda:
        cancelar_archivo(ruta)
    )


# =========================================
# CANCELAR INDIVIDUAL
# =========================================

def cancelar_archivo(ruta):

    if ruta in file_widgets:

        file_widgets[ruta][
            "cancelled"
        ] = True

        file_widgets[ruta][
            "status"
        ].configure(
            text="Cancelado"
        )


# =========================================
# AGREGAR ARCHIVOS
# =========================================

def agregar_archivos(rutas):

    for ruta in rutas:

        if ruta not in archivos:

            archivos.append(ruta)

            crear_item_archivo(ruta)


# =========================================
# DRAG DROP
# =========================================

def drop_files(event):

    rutas = app.tk.splitlist(event.data)

    agregar_archivos(rutas)


# =========================================
# SELECTOR MANUAL
# =========================================

def seleccionar_archivos():

    rutas = filedialog.askopenfilenames(
        title="Seleccionar archivos",
        filetypes=[
            (
                "Archivos compatibles",
                "*.txt *.docx *.pdf"
            )
        ]
    )

    agregar_archivos(rutas)


# =========================================
# LIMPIAR
# =========================================

def limpiar_lista():

    archivos.clear()

    for widget in scroll_frame.winfo_children():

        widget.destroy()

    file_widgets.clear()

    progreso_general.set(0)

    estado_general.configure(
        text="Lista limpiada"
    )


# =========================================
# DESTINO
# =========================================

def seleccionar_carpeta():

    global carpeta_salida

    carpeta = filedialog.askdirectory(
        title="Seleccionar carpeta destino"
    )

    if carpeta:

        carpeta_salida = carpeta

        label_carpeta.configure(
            text=f"Destino:\n{carpeta}"
        )


# =========================================
# CANCELAR TODO
# =========================================

def cancelar():

    global cancelar_conversion

    cancelar_conversion = True

    estado_general.configure(
        text="Cancelando..."
    )


# =========================================
# INICIAR CONVERSION
# =========================================

def iniciar_conversion():

    global cancelar_conversion

    cancelar_conversion = False

    if not archivos:

        messagebox.showwarning(
            "Aviso",
            "No hay archivos"
        )

        return

    boton_convertir.configure(
        state="disabled"
    )

    estado_general.configure(
        text="Generando MP3..."
    )

    hilo = threading.Thread(
        target=lambda:
        asyncio.run(convertir_todos())
    )

    hilo.start()


# =========================================
# CONVERTIR
# =========================================

async def convertir_todos():

    global cancelar_conversion

    try:

        voz = VOICES[
            voz_var.get()
        ]

        total = len(archivos)

        for index, ruta in enumerate(archivos):

            if cancelar_conversion:

                app.after(
                    0,
                    conversion_cancelada
                )

                return

            widgets = file_widgets[ruta]

            # CANCELADO INDIVIDUAL
            if widgets["cancelled"]:

                continue

            app.after(
                0,
                lambda w=widgets:
                w["status"].configure(
                    text="Generando"
                )
            )

            texto = obtener_texto(ruta)

            nombre = os.path.splitext(
                os.path.basename(ruta)
            )[0]

            # DESTINO
            if carpeta_salida:

                salida = os.path.join(
                    carpeta_salida,
                    nombre + ".mp3"
                )

            else:

                salida = (
                    os.path.splitext(ruta)[0]
                    + ".mp3"
                )

            # GENERAR AUDIO
            communicate = edge_tts.Communicate(
                texto,
                voice=voz
            )

            await communicate.save(salida)

            # PROGRESO INDIVIDUAL
            app.after(
                0,
                lambda w=widgets:
                w["progress"].set(1)
            )

            app.after(
                0,
                lambda w=widgets:
                w["status"].configure(
                    text="Completado"
                )
            )

            # PROGRESO GENERAL
            porcentaje = (
                (index + 1) / total
            )

            app.after(
                0,
                lambda p=porcentaje:
                progreso_general.set(p)
            )

        app.after(
            0,
            conversion_exitosa
        )

    except Exception as e:

        app.after(
            0,
            lambda:
            conversion_error(str(e))
        )


# =========================================
# FINALIZAR
# =========================================

def conversion_exitosa():

    boton_convertir.configure(
        state="normal"
    )

    estado_general.configure(
        text="Conversion completada"
    )

    messagebox.showinfo(
        "Completado",
        "Todos los MP3 fueron generados"
    )


def conversion_cancelada():

    boton_convertir.configure(
        state="normal"
    )

    estado_general.configure(
        text="Conversion cancelada"
    )

    messagebox.showwarning(
        "Cancelado",
        "La conversion fue cancelada"
    )


def conversion_error(error):

    boton_convertir.configure(
        state="normal"
    )

    estado_general.configure(
        text="Error"
    )

    messagebox.showerror(
        "Error",
        error
    )


# =========================================
# TITULO
# =========================================

titulo = ctk.CTkLabel(
    app,
    text="Lector Audio IA",
    font=("Arial", 34, "bold"),
    text_color="#DDDDDD"
)

titulo.pack(pady=10)


subtitulo = ctk.CTkLabel(
    app,
    text="TXT • DOCX • PDF",
    font=("Arial", 18),
    text_color="#BBBBBB"
)

subtitulo.pack(pady=5)


# =========================================
# FRAME DRAG DROP
# =========================================

frame_drop = ctk.CTkFrame(
    app,
    width=780,
    height=270
)

frame_drop.pack(pady=10)

frame_drop.pack_propagate(False)


label_drag = ctk.CTkLabel(
    frame_drop,
    text="Arrastra archivos aqui",
    font=("Arial", 18),
    text_color="#AAAAAA"
)

label_drag.pack(pady=10)


# =========================================
# SCROLLABLE FILE LIST
# =========================================

scroll_frame = ctk.CTkScrollableFrame(
    frame_drop,
    width=720,
    height=170
)

scroll_frame.pack(pady=10)


frame_drop.drop_target_register(
    DND_FILES
)

frame_drop.dnd_bind(
    "<<Drop>>",
    drop_files
)


# =========================================
# BOTONES SUPERIORES
# =========================================

frame_botones = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

frame_botones.pack(pady=10)


boton_agregar = ctk.CTkButton(
    frame_botones,
    text="Seleccionar Archivos",
    command=seleccionar_archivos,
    width=220
)

boton_agregar.grid(
    row=0,
    column=0,
    padx=10
)


boton_limpiar = ctk.CTkButton(
    frame_botones,
    text="Limpiar Lista",
    command=limpiar_lista,
    width=180,
    fg_color="#7A0000"
)

boton_limpiar.grid(
    row=0,
    column=1,
    padx=10
)


# =========================================
# DESTINO
# =========================================

boton_carpeta = ctk.CTkButton(
    app,
    text="Seleccionar carpeta destino",
    command=seleccionar_carpeta,
    width=320
)

boton_carpeta.pack(pady=15)


label_carpeta = ctk.CTkLabel(
    app,
    text="Destino:\nMisma carpeta del archivo",
    font=("Arial", 13),
    text_color="#BBBBBB"
)

label_carpeta.pack(pady=5)


# =========================================
# VOCES
# =========================================

label_voz = ctk.CTkLabel(
    app,
    text="Seleccionar voz",
    font=("Arial", 16),
    text_color="#CCCCCC"
)

label_voz.pack(pady=10)


combo = ctk.CTkOptionMenu(
    app,
    values=list(VOICES.keys()),
    variable=voz_var,
    width=320
)

combo.pack(pady=5)


# =========================================
# PROGRESO GENERAL
# =========================================

progreso_general = ctk.CTkProgressBar(
    app,
    width=650,
    height=20
)

progreso_general.pack(pady=10)

progreso_general.set(0)


estado_general = ctk.CTkLabel(
    app,
    text="Esperando archivos...",
    font=("Arial", 14),
    text_color="#BBBBBB"
)

estado_general.pack(pady=10)


# =========================================
# BOTONES FINALES
# =========================================

frame_final = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

frame_final.pack(pady=20)


boton_convertir = ctk.CTkButton(
    frame_final,
    text="Generar MP3",
    command=iniciar_conversion,
    width=250,
    height=50,
    font=("Arial", 18, "bold")
)

boton_convertir.grid(
    row=0,
    column=0,
    padx=15
)


boton_cancelar = ctk.CTkButton(
    frame_final,
    text="Cancelar Todo",
    command=cancelar,
    width=200,
    height=50,
    fg_color="#8B0000",
    hover_color="#AA0000",
    font=("Arial", 16, "bold")
)

boton_cancelar.grid(
    row=0,
    column=1,
    padx=15
)


# =========================================
# START
# =========================================

app.mainloop()