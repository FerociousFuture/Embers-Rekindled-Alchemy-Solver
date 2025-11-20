import tkinter as tk
from tkinter import ttk, messagebox
from itertools import product
from typing import List, Dict, Any, Tuple

# --- Configuracion Base (5 items) ---
TODOS_LOS_ITEMS: Dict[str, str] = {
    'L': 'Plomo',
    'D': 'Dawstone',
    'C': 'Cobre',
    'H': 'Hierro',
    'P': 'Plata'
}
# COLORES
COLOR_MAP_TODOS: Dict[str, str] = {
    'Plomo': '#CE93D8',    # Morado claro 
    'Dawstone': '#FFEB3B', # Amarillo
    'Cobre': '#FF7043',    # Naranja
    'Hierro': '#607D8B',   # Gris Azulado
    'Plata': '#FFFFFF'     # Blanco
}
# Colores de la UI
BG_DARK = '#212121' 
BG_MEDIUM = '#424242' 
TEXT_LIGHT = '#FFFFFF' 
BORDER_COLOR = '#616161' 

# Variables de configuracion global
GLOBAL_ITEMS: List[str] = []
GLOBAL_LONGITUD: int = 0

# Variables de estado y UI
posibilidades_restantes: List[List[str]] = []
intentos_realizados: List[Tuple[List[str], Tuple[int, int]]] = []
canvas_sugerencia: Any = None
combobox_intentos: List[ttk.Combobox] = [] 
estado_label: Any = None
log_text: Any = None
naranja_spinbox: Any = None
gris_spinbox: Any = None
root: Any = None
config_root: Any = None

# --- Logica para resolver ---

# - Pistas -

def evaluar_intento(secreto: List[str], intento: List[str]) -> Tuple[int, int]:
    """Calcula las pistas."""
    n = len(secreto)
    naranjas = 0
    marcado_secreto = [False] * n
    marcado_intento = [False] * n
    
    # 1. Contar Naranjas
    for i in range(n):
        if intento[i] == secreto[i]:
            naranjas += 1
            marcado_secreto[i] = True
            marcado_intento[i] = True
            
    # 2. Contar Grises
    grises = 0
    for i in range(n):
        if not marcado_intento[i]: 
            for j in range(n):
                if not marcado_secreto[j] and intento[i] == secreto[j]:
                    grises += 1
                    marcado_secreto[j] = True 
                    break 
                        
    return (naranjas, grises)

def generar_combinaciones(items: List[str], longitud: int) -> List[List[str]]:
    """Genera todas las combinaciones posibles."""
    return [list(c) for c in product(items, repeat=longitud)]

# --- Funciones de la Interfaz ---

def iniciar_juego():
    """Inicializa el juego y limpia la interfaz."""
    global posibilidades_restantes, intentos_realizados
        
    posibilidades_restantes = generar_combinaciones(GLOBAL_ITEMS, GLOBAL_LONGITUD)
    intentos_realizados = []
    
    for cb in combobox_intentos:
        cb.set('')
        
    naranja_spinbox.delete(0, tk.END)
    naranja_spinbox.insert(0, 0)
    gris_spinbox.delete(0, tk.END)
    gris_spinbox.insert(0, 0)
    
    log_text.delete(1.0, tk.END)
    
    actualizar_estado()

def actualizar_estado():
    """Actualiza la visualizacion de estado y sugerencia."""
    global canvas_sugerencia
    
    num_restantes = len(posibilidades_restantes)
    total_posibles = len(GLOBAL_ITEMS) ** GLOBAL_LONGITUD
    
    if num_restantes == 1:
        solucion_encontrada = posibilidades_restantes[0]
        resultado = f"¡SOLUCIoN ENCONTRADA! El codigo es:\n{' '.join(solucion_encontrada)}"
        messagebox.showinfo("exito", resultado)
        estado_label.config(text=f"Intentos restantes: {len(intentos_realizados)} de {num_restantes} (Total inicial: {total_posibles})", fg='lime')
        dibujar_sugerencia(solucion_encontrada, canvas_sugerencia)
        return

    if num_restantes == 0:
        estado_label.config(text="ERROR: No quedan posibilidades. Revise sus pistas.", fg='red')
        dibujar_sugerencia([], canvas_sugerencia)
        return

    siguiente_intento = posibilidades_restantes[0]
    
    estado_label.config(text=f"Intentos restantes: {len(intentos_realizados)} de {num_restantes} (Total inicial: {total_posibles})", fg=TEXT_LIGHT)
    
    dibujar_sugerencia(siguiente_intento, canvas_sugerencia)
    
    log_text.delete(1.0, tk.END)
    for i, (intento, pistas) in enumerate(intentos_realizados):
        log_text.insert(tk.END, f"Intento {i+1}: {' '.join(intento)} -> {pistas[0]} N, {pistas[1]} G\n")


def dibujar_sugerencia(sugerencia_lista: List[str], canvas_widget: Any):
    """Dibuja los circulos de colores para la sugerencia en el canvas."""
    canvas_widget.delete("all")
    if not sugerencia_lista:
        return

    circle_size = 25 
    padding = 5 
    
    canvas_width = canvas_widget.winfo_width()
    if canvas_width < 1: 
        canvas_width = 450
    
    total_circles_width = GLOBAL_LONGITUD * circle_size + (GLOBAL_LONGITUD - 1) * padding
    start_x = (canvas_width - total_circles_width) / 2
    if start_x < 0: start_x = 5 

    for i, item_name in enumerate(sugerencia_lista):
        color = COLOR_MAP_TODOS.get(item_name, 'gray')
        x1 = start_x + i * (circle_size + padding)
        y1 = 5 
        x2 = x1 + circle_size
        y2 = y1 + circle_size
        canvas_widget.create_oval(x1, y1, x2, y2, fill=color, outline='black', width=2)
        
        abreviatura_item = [k for k, v in TODOS_LOS_ITEMS.items() if v == item_name][0]
        canvas_widget.create_text(x1 + circle_size/2, y1 + circle_size/2, text=abreviatura_item, fill='black', font=('Arial', 9, 'bold'))


def procesar_intento():
    """Recoge los datos de entrada, aplica el filtro y actualiza la interfaz."""
    global posibilidades_restantes
    
    # 1. Recoger y validar el intento
    intento_lista_nombres = []
    for i, cb in enumerate(combobox_intentos):
        item_seleccionado = cb.get()
        if not item_seleccionado:
            messagebox.showerror("Error de Entrada", f"Seleccione un item para la posicion {i+1}.")
            return
        intento_lista_nombres.append(item_seleccionado)

    # 2. Recoger y validar las pistas
    try:
        naranjas = int(naranja_spinbox.get())
        grises = int(gris_spinbox.get())
        if not (0 <= naranjas + grises <= GLOBAL_LONGITUD and naranjas >= 0 and grises >= 0):
            messagebox.showerror("Error de Pistas", f"Pistas invalidas. La suma no puede ser mayor a {GLOBAL_LONGITUD}.")
            return
    except ValueError:
        messagebox.showerror("Error de Entrada", "Las pistas deben ser numeros enteros.")
        return
    
    pistas_obtenidas = (naranjas, grises)
    
    # 3. Aplicar el filtro
    if naranjas == GLOBAL_LONGITUD:
        messagebox.showinfo("Ganador", f"Codigo resuelto: {' '.join(intento_lista_nombres)}")
        iniciar_juego()
        return

    nueva_lista_posibles = []
    
    for codigo_posible in posibilidades_restantes:
        pistas_hipoteticas = evaluar_intento(codigo_posible, intento_lista_nombres)
        
        if pistas_hipoteticas == pistas_obtenidas:
            nueva_lista_posibles.append(codigo_posible)
            
    posibilidades_restantes = nueva_lista_posibles
    intentos_realizados.append((intento_lista_nombres, pistas_obtenidas))
    
    # 4. Limpiar y actualizar
    for cb in combobox_intentos:
        cb.set('')
    naranja_spinbox.delete(0, tk.END)
    naranja_spinbox.insert(0, 0)
    gris_spinbox.delete(0, tk.END)
    gris_spinbox.insert(0, 0)
    
    actualizar_estado()

# --- Funciones de Transicion ---

def volver_a_configuracion():
    """Destruye la ventana principal y vuelve a lanzar la configuracion."""
    global root
    if root:
        root.destroy()
    configurar_interfaz()

# --- Ventana de Configuracion ---

def lanzar_solucionador():
    """Toma la configuracion de la ventana y lanza la interfaz principal."""
    global GLOBAL_LONGITUD, GLOBAL_ITEMS, config_root
    
    # 1. Obtener longitud
    try:
        longitud = int(longitud_entry.get())
        if not (2 <= longitud <= 6):
            messagebox.showerror("Error", "La longitud debe ser un numero entre 2 y 6.")
            return
        GLOBAL_LONGITUD = longitud
    except ValueError:
        messagebox.showerror("Error", "Ingrese una longitud valida (numero entero).")
        return
        
    # 2. Obtener items seleccionados
    items_seleccionados = [var.get() for var in item_vars if var.get() != '0']
    
    if len(items_seleccionados) < 2:
        messagebox.showerror("Error", "Seleccione al menos 2 items.")
        return
    
    GLOBAL_ITEMS = items_seleccionados
    
    # 3. Cerrar ventana de configuracion
    config_root.destroy()
    
    # 4. Iniciar la ventana principal
    lanzar_ventana_principal()

def configurar_interfaz():
    """Crea y muestra la ventana de configuracion inicial."""
    global config_root, longitud_entry, item_vars
    
    config_root = tk.Tk()
    config_root.title("Configuracion de Mastermind")
    config_root.geometry("400x450")
    config_root.resizable(False, False)
    config_root.configure(bg=BG_DARK)
    
    main_frame = tk.Frame(config_root, padx=20, pady=20, bg=BG_MEDIUM, bd=2, relief=tk.RAISED)
    main_frame.pack(pady=20, padx=20)
    
    # --- Configuracion de Longitud ---
    tk.Label(main_frame, text="1. Espacios en la receta:", font=('Arial', 11, 'bold'), bg=BG_MEDIUM, fg=TEXT_LIGHT).pack(pady=5)
    longitud_entry = tk.Entry(main_frame, width=5, font=('Arial', 10), justify='center', bg='#333333', fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT)
    longitud_entry.insert(0, '6') 
    longitud_entry.pack()
    tk.Label(main_frame, text="(Rango: 2 a 6)", font=('Arial', 9), bg=BG_MEDIUM, fg='#BDBDBD').pack()
    
    # --- Seleccion de items ---
    tk.Label(main_frame, text="\n2. Seleccionar los aspectos en la receta:", font=('Arial', 11, 'bold'), bg=BG_MEDIUM, fg=TEXT_LIGHT).pack(pady=5)
    
    items_frame = tk.Frame(main_frame, bg=BG_MEDIUM)
    items_frame.pack()
    
    item_vars = []
    
    for i, (abrev, name) in enumerate(TODOS_LOS_ITEMS.items()):
        var = tk.StringVar(value=0)
        item_vars.append(var)
        
        cb = tk.Checkbutton(items_frame, text=f"{name} ({abrev})", variable=var, 
                            onvalue=name, offvalue='0', 
                            fg=COLOR_MAP_TODOS.get(name, TEXT_LIGHT), font=('Arial', 10, 'bold'),
                            bg=BG_MEDIUM, selectcolor='#333333', activebackground='#616161', activeforeground=TEXT_LIGHT)
        
        # Marcar los 5 items por defecto
        var.set(name)

        cb.grid(row=i // 2, column=i % 2, sticky='w', padx=10)
    
    # Boton de inicio
    tk.Button(main_frame, text="Iniciar Solucionador", command=lanzar_solucionador, 
              bg='#4CAF50', fg='white', font=('Arial', 11, 'bold')).pack(pady=20)

    config_root.mainloop()

# --- Ventana Principal del Solver (AJUSTADA) ---

def lanzar_ventana_principal():
    """Crea y muestra la interfaz principal del Solver."""
    global root, estado_label, canvas_sugerencia, log_text, naranja_spinbox, gris_spinbox, combobox_intentos
    
    root = tk.Tk()
    root.title(f"Mastermind Solver ({GLOBAL_LONGITUD} Posiciones, {len(GLOBAL_ITEMS)} items)")
    root.geometry("650x700") 
    root.configure(bg=BG_DARK)
    root.resizable(False, False) 

    # Estilos
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('TCombobox', fieldbackground='white', background=BG_MEDIUM, foreground='black', selectbackground='lightgray', selectforeground='black')
    style.map('TCombobox', fieldbackground=[('readonly','white')])


    # --- Seccion 1: Encabezado ---
    header_frame = tk.Frame(root, padx=15, pady=10, bg=BG_DARK)
    header_frame.pack(pady=10, fill=tk.X)

    tk.Label(header_frame, text=f"Codigo de {GLOBAL_LONGITUD} Espacios", font=('Arial', 14, 'bold'), fg='white', bg=BG_DARK).pack()
    
    items_info = tk.Frame(header_frame, bg=BG_DARK)
    items_info.pack(pady=5)
    for name in GLOBAL_ITEMS:
        abrev = [k for k, v in TODOS_LOS_ITEMS.items() if v == name][0]
        tk.Label(items_info, text=f"{abrev}: {name}", 
                 fg=COLOR_MAP_TODOS.get(name, TEXT_LIGHT), 
                 font=('Arial', 10, 'bold'), bg=BG_DARK).pack(side=tk.LEFT, padx=8)

    # --- Seccion 2: Estado del Juego (AJUSTE CRUCIAL DEL LAYOUT) ---
    status_frame = tk.Frame(root, padx=15, pady=10, bd=1, relief=tk.FLAT, bg=BG_DARK, highlightbackground=BORDER_COLOR, highlightthickness=1)
    status_frame.pack(pady=10, fill=tk.X)
    
    # Usamos GRID para controlar el espacio de manera precisa
    status_frame.columnconfigure(0, weight=1) # Columna 0 toma el espacio restante
    status_frame.columnconfigure(1, weight=0) # Columna 1 solo toma el espacio del Canvas

    # Etiqueta de Estado (Izquierda)
    tk.Label(status_frame, text="Intentos restantes:", font=('Arial', 11), bg=BG_DARK, fg=TEXT_LIGHT).grid(row=0, column=0, sticky='w', pady=5)
    estado_label = tk.Label(status_frame, text="0 de 0", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_DARK)
    estado_label.grid(row=1, column=0, sticky='w')

    # Canvas de Sugerencia (Derecha - ANCHO AUMENTADO a 450)
    canvas_sugerencia = tk.Canvas(status_frame, width=450, height=40, bg=BG_MEDIUM, bd=1, relief=tk.SUNKEN, highlightthickness=0)
    canvas_sugerencia.grid(row=0, column=1, rowspan=2, padx=5, sticky='e')
    canvas_sugerencia.bind("<Configure>", lambda event: dibujar_sugerencia(posibilidades_restantes[0] if posibilidades_restantes else [], canvas_sugerencia))

    # Boton Reiniciar
    tk.Button(root, text="Reiniciar Juego", command=iniciar_juego, bg='#FFC107', fg='black', font=('Arial', 10, 'bold')).pack(pady=5)
    
    # NUEVO BOToN: Cambiar Configuracion
    tk.Button(root, text="Cambiar Configuracion (Reiniciar)", command=volver_a_configuracion, bg='#9E9E9E', fg='black', font=('Arial', 10, 'bold')).pack(pady=5)


    # --- Seccion 3: Entrada de Datos del Usuario ---
    input_frame = tk.Frame(root, padx=15, pady=15, bg=BG_MEDIUM)
    input_frame.pack(pady=15, fill=tk.X)

    tk.Label(input_frame, text="ultimo Intento:", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_MEDIUM).grid(row=0, column=0, columnspan=GLOBAL_LONGITUD, pady=5)

    # Combobox para cada posicion del intento
    combobox_intentos = []
    item_options_display = GLOBAL_ITEMS
    
    for i in range(GLOBAL_LONGITUD):
        cb = ttk.Combobox(input_frame, values=item_options_display, state='readonly', width=10)
        cb.grid(row=1, column=i, padx=2, pady=5)
        combobox_intentos.append(cb)

    # Pistas Obtenidas
    pista_label_frame = tk.Frame(input_frame, bg=BG_MEDIUM)
    pista_label_frame.grid(row=2, column=0, columnspan=GLOBAL_LONGITUD, pady=10)
    tk.Label(pista_label_frame, text="Pistas Obtenidas:", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_MEDIUM).pack()
    
    pista_input_frame = tk.Frame(input_frame, bg=BG_MEDIUM)
    pista_input_frame.grid(row=3, column=0, columnspan=GLOBAL_LONGITUD, pady=5)

    # Naranjas
    tk.Label(pista_input_frame, text="Naranjas (Correcto):", font=('Arial', 10), fg=TEXT_LIGHT, bg=BG_MEDIUM).pack(side=tk.LEFT, padx=10)
    naranja_spinbox = tk.Spinbox(pista_input_frame, from_=0, to=GLOBAL_LONGITUD, width=3, font=('Arial', 10), bg='#333333', fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT)
    naranja_spinbox.pack(side=tk.LEFT)

    # Grises
    tk.Label(pista_input_frame, text="Grises (No el lugar):", font=('Arial', 10), fg=TEXT_LIGHT, bg=BG_MEDIUM).pack(side=tk.LEFT, padx=10)
    gris_spinbox = tk.Spinbox(pista_input_frame, from_=0, to=GLOBAL_LONGITUD, width=3, font=('Arial', 10), bg='#333333', fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT)
    gris_spinbox.pack(side=tk.LEFT)

    # Boton Aplicar
    tk.Button(input_frame, text="Aplicar Intento y Filtrar Posibilidades", command=procesar_intento, bg='#007BFF', fg='white', font=('Arial', 11, 'bold')).grid(row=4, column=0, columnspan=GLOBAL_LONGITUD, pady=15)

    # --- Seccion 4: Historial ---
    tk.Label(root, text="Historial de Intentos:", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_DARK).pack(pady=5)

    log_text = tk.Text(root, height=10, width=80, state=tk.NORMAL, font=('Consolas', 9), wrap=tk.WORD, bg='#333333', fg=TEXT_LIGHT, bd=1, relief=tk.SUNKEN) 
    log_text.pack(pady=5)

    iniciar_juego() 
    root.mainloop()

# --- Inicio del Programa ---
if __name__ == "__main__":
    configurar_interfaz()