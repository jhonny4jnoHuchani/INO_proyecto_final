"""
SIMULADOR DE VIDEO TIENDA - INVESTIGACIÓN OPERATIVA
Análisis de inventario óptimo para First-Run Videos
"""
import tkinter as tk
from tkinter import ttk, messagebox
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
from collections import defaultdict

class SimuladorVideoTienda:
    """
    Clase principal que maneja la simulación de la tienda de videos
    y el análisis del inventario óptimo
    """
    
    def __init__(self):
        """Inicializa la aplicación y configura la interfaz"""
        self.root = tk.Tk()
        self.configurar_ventana()
        self.inicializar_datos()
        self.configurar_estilos()
        self.crear_interfaz()
        
    def configurar_ventana(self):
        """Configura los parámetros básicos de la ventana principal"""
        self.root.title("Simulador de Video Tienda - Análisis IO")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f5f6fa')
        
    def inicializar_datos(self):
        """Inicializa variables y estructuras de datos para la simulación"""
        # Parámetros del problema
        self.costo_compra = 25  # $ por copia
        self.precio_renta = 3   # $ por día por copia
        self.valor_reventa = 5  # $ por copia
        self.dias_mes = 30      # días de operación
        
        # Distribución de probabilidad de demanda (de las imágenes)
        self.distribucion_demanda = {
            0: 0.15,
            1: 0.25,
            2: 0.45,
            3: 0.10,
            4: 0.05
        }
        
        # Intervalos para simulación (de las imágenes)
        self.intervalos_demanda = [
            (0, 0.15, 0),
            (0.15, 0.40, 1),
            (0.40, 0.85, 2),
            (0.85, 0.95, 3),
            (0.95, 1.00, 4)
        ]
        
        # Variables de simulación
        self.resultados_teoricos = {}
        self.resultados_simulacion = {}
        self.historial_dias = []
        self.simulaciones_realizadas = 0
        
    def configurar_estilos(self):
        """Configura los estilos visuales de los widgets"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TFrame', background='#f5f6fa')
        self.style.configure('TLabel', background='#f5f6fa', font=('Arial', 10))
        self.style.configure('Title.TLabel', font=('Arial', 14, 'bold'), foreground='#2c3e50')
        self.style.configure('Result.TLabel', font=('Arial', 12, 'bold'), foreground='#27ae60')
        self.style.configure('TNotebook', background='#f5f6fa')
        self.style.configure('TNotebook.Tab', padding=[20, 10], font=('Arial', 11, 'bold'))
        
    def crear_interfaz(self):
        """Construye todos los componentes de la interfaz gráfica"""
        self.crear_titulo()
        self.crear_panel_control()
        self.crear_notebook_pestanas()
        
    def crear_titulo(self):
        """Crea el título principal de la aplicación"""
        titulo_frame = ttk.Frame(self.root)
        titulo_frame.pack(pady=10, fill='x')
        
        titulo = ttk.Label(titulo_frame, 
                          text="SIMULADOR FIRST-RUN VIDEOS - ANÁLISIS DE INVENTARIO ÓPTIMO", 
                          style='Title.TLabel')
        titulo.pack()
        
        descripcion = ttk.Label(titulo_frame, 
                               text="Costo: $25 por copia | Renta: $3 por día | Reventa: $5 por copia | Mes: 30 días",
                               font=('Arial', 10), foreground='#7f8c8d')
        descripcion.pack(pady=5)
        
    def crear_panel_control(self):
        """Crea el panel con botones y controles de simulación"""
        frame_control = ttk.LabelFrame(self.root, text="Controles de Simulación")
        frame_control.pack(pady=10, fill='x', padx=20)
        
        # Primera fila de botones
        btn_frame1 = ttk.Frame(frame_control)
        btn_frame1.pack(pady=10)
        
        btn_teorico = ttk.Button(btn_frame1, text="🧮 Calcular Teórico", 
                                command=self.calcular_teorico)
        btn_teorico.pack(side='left', padx=5)
        
        btn_simular = ttk.Button(btn_frame1, text="🎲 Simular 1 Mes", 
                                command=self.simular_un_mes)
        btn_simular.pack(side='left', padx=5)
        
        btn_simular_multi = ttk.Button(btn_frame1, text="📊 Simular 1,000 Meses", 
                                      command=lambda: self.simular_varios_meses(1000))
        btn_simular_multi.pack(side='left', padx=5)
        
        btn_comparar = ttk.Button(btn_frame1, text="📈 Comparar Métodos", 
                                 command=self.comparar_metodos)
        btn_comparar.pack(side='left', padx=5)
        
        # Segunda fila de controles
        btn_frame2 = ttk.Frame(frame_control)
        btn_frame2.pack(pady=5)
        
        btn_limpiar = ttk.Button(btn_frame2, text="🔄 Limpiar Datos", 
                                command=self.limpiar_datos)
        btn_limpiar.pack(side='left', padx=5)
        
        btn_exportar = ttk.Button(btn_frame2, text="💾 Exportar Resultados", 
                                 command=self.exportar_resultados)
        btn_exportar.pack(side='left', padx=5)
        
    def crear_notebook_pestanas(self):
        """Crea un notebook con pestañas para organizar la información"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Pestaña 1: Datos y Parámetros
        self.frame_datos = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_datos, text="📋 Datos del Problema")
        self.crear_panel_datos()
        
        # Pestaña 2: Cálculo Teórico
        self.frame_teorico = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_teorico, text="🧮 Cálculo Teórico")
        self.crear_panel_teorico()
        
        # Pestaña 3: Simulación
        self.frame_simulacion = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_simulacion, text="🎲 Simulación")
        self.crear_panel_simulacion()
        
        # Pestaña 4: Comparación
        self.frame_comparacion = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_comparacion, text="📊 Comparación")
        self.crear_panel_comparacion()
        
        # Pestaña 5: Recomendación
        self.frame_recomendacion = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_recomendacion, text="🎯 Recomendación")
        self.crear_panel_recomendacion()
        
    def crear_panel_datos(self):
        """Crea el panel con los datos del problema"""
        main_frame = ttk.Frame(self.frame_datos)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame con scroll
        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Datos del problema
        datos_frame = ttk.LabelFrame(scrollable_frame, text="📊 Datos del Problema", padding=20)
        datos_frame.pack(pady=10, fill='x', padx=20)
        
        # Parámetros
        params_frame = ttk.Frame(datos_frame)
        params_frame.pack(pady=10, fill='x')
        
        params = [
            ("💰 Costo de compra por copia:", "$25"),
            ("🎬 Precio de renta diario:", "$3 por día"),
            ("🔄 Valor de reventa:", "$5 por copia"),
            ("📅 Duración del período:", "30 días"),
            ("📦 Opciones de pedido:", "0, 1, 2, 3, 4 copias")
        ]
        
        for i, (label, valor) in enumerate(params):
            ttk.Label(params_frame, text=label, font=('Arial', 11)).grid(row=i, column=0, sticky='w', pady=5)
            ttk.Label(params_frame, text=valor, font=('Arial', 11, 'bold')).grid(row=i, column=1, sticky='w', padx=20, pady=5)
        
        # Distribución de demanda
        demanda_frame = ttk.LabelFrame(datos_frame, text="📈 Distribución de Demanda Diaria", padding=20)
        demanda_frame.pack(pady=20, fill='x')
        
        # Tabla de distribución
        columns = ('Demanda', 'Probabilidad', 'Prob. Acumulada', 'Intervalo para Simulación')
        tree = ttk.Treeview(demanda_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Insertar datos
        acumulado = 0
        for demanda, prob in self.distribucion_demanda.items():
            intervalo_inicio = acumulado
            acumulado += prob
            intervalo_fin = acumulado
            
            if demanda == 0:
                intervalo_str = f"[0 - {intervalo_fin:.2f}]"
            else:
                intervalo_str = f"({intervalo_inicio:.2f} - {intervalo_fin:.2f}]"
            
            tree.insert('', tk.END, values=(
                demanda, 
                f"{prob:.2f}", 
                f"{acumulado:.2f}", 
                intervalo_str
            ))
        
        tree.pack(fill='x')
        
        # Explicación del método de simulación
        explicacion_frame = ttk.LabelFrame(scrollable_frame, text="🎯 Método de Simulación", padding=20)
        explicacion_frame.pack(pady=20, fill='x', padx=20)
        
        explicacion = """
        1. Se generan números aleatorios uniformes entre 0 y 1
        2. Según el intervalo donde caiga el número, se asigna la demanda:
           • [0.00 - 0.15] → Demanda = 0
           • (0.15 - 0.40] → Demanda = 1  
           • (0.40 - 0.85] → Demanda = 2
           • (0.85 - 0.95] → Demanda = 3
           • (0.95 - 1.00] → Demanda = 4
        3. Para cada cantidad de copias (0-4), se calculan las rentas diarias
        4. Se acumulan las rentas durante 30 días
        5. Al final del mes se suman las reventas y se restan los costos
        """
        
        ttk.Label(explicacion_frame, text=explicacion, font=('Arial', 10), 
                 justify='left').pack()
        
    def crear_panel_teorico(self):
        """Crea el panel para cálculo teórico"""
        main_frame = ttk.Frame(self.frame_teorico)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame con scroll
        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título
        ttk.Label(scrollable_frame, text="CÁLCULO TEÓRICO - MÉTODO PROBABILÍSTICO", 
                 font=('Arial', 14, 'bold'), foreground='#2c3e50').pack(pady=20)
        
        # Explicación del cálculo
        explicacion = """
        Para cada cantidad de copias Q (0-4), se calcula:
        
        1. Valor esperado de rentas diarias: E[min(Q, Demanda)]
        2. Ingresos mensuales por renta: 30 × $3 × E[min(Q, Demanda)]
        3. Valor de reventa: Q × $5
        4. Costo de compra: Q × $25
        5. Ganancia neta: Ingresos + Reventa - Costo
        
        Donde: E[min(Q, Demanda)] = Σ_{d=0}^{4} min(Q, d) × P(Demanda = d)
        """
        
        ttk.Label(scrollable_frame, text=explicacion, font=('Arial', 11), 
                 justify='left').pack(pady=10, padx=20)
        
        # Frame para resultados
        resultados_frame = ttk.LabelFrame(scrollable_frame, text="Resultados Teóricos", padding=20)
        resultados_frame.pack(pady=20, fill='x', padx=20)
        
        # Tabla de resultados
        columns = ('Cantidad', 'Costo Compra', 'E[min(Q,D)]', 'Ingreso/Día', 
                  'Ingreso/Mes', 'Reventa', 'Ganancia Neta')
        self.tree_teorico = ttk.Treeview(resultados_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            self.tree_teorico.heading(col, text=col)
            self.tree_teorico.column(col, width=120)
        
        self.tree_teorico.pack(fill='x')
        
        # Botón para calcular
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="Calcular Resultados Teóricos", 
                  command=self.calcular_teorico).pack()
        
        # Gráfico de ganancias teóricas
        graf_frame = ttk.LabelFrame(scrollable_frame, text="Gráfico de Ganancias Teóricas", padding=20)
        graf_frame.pack(pady=20, fill='both', expand=True, padx=20)
        
        self.fig_teorico, self.ax_teorico = plt.subplots(figsize=(10, 5))
        self.canvas_teorico = FigureCanvasTkAgg(self.fig_teorico, master=graf_frame)
        self.canvas_teorico.get_tk_widget().pack(fill='both', expand=True)
        
    def crear_panel_simulacion(self):
        """Crea el panel para simulación Monte Carlo"""
        main_frame = ttk.Frame(self.frame_simulacion)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame con scroll
        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título
        ttk.Label(scrollable_frame, text="SIMULACIÓN MONTE CARLO", 
                 font=('Arial', 14, 'bold'), foreground='#2c3e50').pack(pady=20)
        
        # Controles de simulación
        controles_frame = ttk.LabelFrame(scrollable_frame, text="Controles de Simulación", padding=20)
        controles_frame.pack(pady=10, fill='x', padx=20)
        
        # Número de simulaciones
        sim_frame = ttk.Frame(controles_frame)
        sim_frame.pack(pady=10)
        
        ttk.Label(sim_frame, text="Número de meses a simular:", 
                 font=('Arial', 11)).pack(side='left', padx=10)
        
        self.n_simulaciones_var = tk.IntVar(value=1000)
        entry_sim = ttk.Entry(sim_frame, textvariable=self.n_simulaciones_var, width=10)
        entry_sim.pack(side='left', padx=10)
        
        btn_simular = ttk.Button(sim_frame, text="Ejecutar Simulación", 
                                command=self.ejecutar_simulacion)
        btn_simular.pack(side='left', padx=10)
        
        # Tabla de simulaciones diarias (como en la imagen)
        tabla_frame = ttk.LabelFrame(scrollable_frame, text="Simulación de un Mes (30 días)", padding=20)
        tabla_frame.pack(pady=20, fill='x', padx=20)
        
        # Crear Treeview con scroll
        tree_frame = ttk.Frame(tabla_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ['Día', '# Aleatorio', 'Demanda', '1 Copia', '2 Copias', '3 Copias', '4 Copias']
        self.tree_simulacion = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree_simulacion.heading(col, text=col)
            self.tree_simulacion.column(col, width=100)
        
        # Scrollbar para la tabla
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_simulacion.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree_simulacion.xview)
        self.tree_simulacion.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree_simulacion.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Resultados de simulación
        resultados_frame = ttk.LabelFrame(scrollable_frame, text="Resultados Promedio de Simulación", padding=20)
        resultados_frame.pack(pady=20, fill='x', padx=20)
        
        columns_res = ('Cantidad', 'Ganancia Promedio', 'Mínimo', 'Máximo', 'Desviación')
        self.tree_resultados_sim = ttk.Treeview(resultados_frame, columns=columns_res, show='headings', height=6)
        
        for col in columns_res:
            self.tree_resultados_sim.heading(col, text=col)
            self.tree_resultados_sim.column(col, width=120)
        
        self.tree_resultados_sim.pack(fill='x')
        
    def crear_panel_comparacion(self):
        """Crea el panel para comparar métodos"""
        main_frame = ttk.Frame(self.frame_comparacion)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame con scroll
        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título
        ttk.Label(scrollable_frame, text="COMPARACIÓN: MÉTODO TEÓRICO vs SIMULACIÓN", 
                 font=('Arial', 14, 'bold'), foreground='#2c3e50').pack(pady=20)
        
        # Tabla comparativa
        comparacion_frame = ttk.LabelFrame(scrollable_frame, text="Comparativa de Resultados", padding=20)
        comparacion_frame.pack(pady=20, fill='x', padx=20)
        
        columns = ['Cantidad', 'Ganancia Teórica', 'Ganancia Simulada', 'Diferencia', 'Diferencia %']
        self.tree_comparacion = ttk.Treeview(comparacion_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            self.tree_comparacion.heading(col, text=col)
            self.tree_comparacion.column(col, width=120)
        
        self.tree_comparacion.pack(fill='x')
        
        # Gráfico de comparación
        graf_frame = ttk.LabelFrame(scrollable_frame, text="Gráfico Comparativo", padding=20)
        graf_frame.pack(pady=20, fill='both', expand=True, padx=20)
        
        self.fig_comparacion, self.ax_comparacion = plt.subplots(figsize=(10, 6))
        self.canvas_comparacion = FigureCanvasTkAgg(self.fig_comparacion, master=graf_frame)
        self.canvas_comparacion.get_tk_widget().pack(fill='both', expand=True)
        
    def crear_panel_recomendacion(self):
        """Crea el panel con la recomendación final"""
        main_frame = ttk.Frame(self.frame_recomendacion)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame con scroll
        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título
        ttk.Label(scrollable_frame, text="🎯 RECOMENDACIÓN FINAL", 
                 font=('Arial', 16, 'bold'), foreground='#2c3e50').pack(pady=30)
        
        # Texto de recomendación
        self.recomendacion_var = tk.StringVar(
            value="Ejecuta primero el cálculo teórico y/o la simulación para obtener una recomendación."
        )
        
        recomendacion_label = ttk.Label(scrollable_frame, textvariable=self.recomendacion_var,
                                       font=('Arial', 12), justify='left', wraplength=800)
        recomendacion_label.pack(pady=20, padx=50)
        
        # Análisis marginal
        analisis_frame = ttk.LabelFrame(scrollable_frame, text="📊 Análisis Marginal", padding=20)
        analisis_frame.pack(pady=30, fill='x', padx=50)
        
        self.analisis_marginal_var = tk.StringVar(value="")
        ttk.Label(analisis_frame, textvariable=self.analisis_marginal_var,
                 font=('Arial', 11), justify='left').pack()
        
        # Gráfico de ganancias óptimas
        graf_frame = ttk.LabelFrame(scrollable_frame, text="Ganancias por Cantidad de Copias", padding=20)
        graf_frame.pack(pady=20, fill='both', expand=True, padx=50)
        
        self.fig_recomendacion, self.ax_recomendacion = plt.subplots(figsize=(10, 5))
        self.canvas_recomendacion = FigureCanvasTkAgg(self.fig_recomendacion, master=graf_frame)
        self.canvas_recomendacion.get_tk_widget().pack(fill='both', expand=True)
        
        # Resumen ejecutivo
        resumen_frame = ttk.LabelFrame(scrollable_frame, text="📋 Resumen Ejecutivo", padding=20)
        resumen_frame.pack(pady=30, fill='x', padx=50)
        
        self.resumen_var = tk.StringVar(value="")
        ttk.Label(resumen_frame, textvariable=self.resumen_var,
                 font=('Arial', 11), justify='left').pack()
        
    # ==================== MÉTODOS DE CÁLCULO ====================
    
    def calcular_teorico(self):
        """Calcula los resultados teóricos usando probabilidades"""
        resultados = []
        
        for q in range(0, 5):  # q = 0, 1, 2, 3, 4
            # Calcular E[min(q, demanda)]
            esperanza_rentas = 0
            for demanda, prob in self.distribucion_demanda.items():
                rentas_posibles = min(q, demanda)
                esperanza_rentas += rentas_posibles * prob
            
            # Cálculos
            costo_compra = q * self.costo_compra
            ingreso_diario = esperanza_rentas * self.precio_renta
            ingreso_mensual = ingreso_diario * self.dias_mes
            valor_reventa = q * self.valor_reventa
            ganancia_neta = ingreso_mensual + valor_reventa - costo_compra
            
            resultados.append({
                'q': q,
                'costo_compra': costo_compra,
                'esperanza_rentas': esperanza_rentas,
                'ingreso_diario': ingreso_diario,
                'ingreso_mensual': ingreso_mensual,
                'valor_reventa': valor_reventa,
                'ganancia_neta': ganancia_neta
            })
            
            # Guardar para uso posterior
            self.resultados_teoricos[q] = ganancia_neta
        
        # Actualizar tabla
        self.actualizar_tabla_teorica(resultados)
        
        # Actualizar gráfico
        self.actualizar_grafico_teorico(resultados)
        
        # Mostrar mensaje
        mejor_q = max(self.resultados_teoricos, key=self.resultados_teoricos.get)
        messagebox.showinfo("Cálculo Teórico Completado", 
                          f"✅ Cálculo teórico completado.\n\n"
                          f"🎯 Recomendación teórica: Pedir {mejor_q} copias\n"
                          f"💰 Ganancia esperada: ${self.resultados_teoricos[mejor_q]:.2f}")
        
        # Actualizar recomendación
        self.actualizar_recomendacion()
        
        return resultados
    
    def actualizar_tabla_teorica(self, resultados):
        """Actualiza la tabla de resultados teóricos"""
        # Limpiar tabla
        for item in self.tree_teorico.get_children():
            self.tree_teorico.delete(item)
        
        # Insertar nuevos resultados
        for res in resultados:
            self.tree_teorico.insert('', tk.END, values=(
                res['q'],
                f"${res['costo_compra']:.2f}",
                f"{res['esperanza_rentas']:.3f}",
                f"${res['ingreso_diario']:.2f}",
                f"${res['ingreso_mensual']:.2f}",
                f"${res['valor_reventa']:.2f}",
                f"${res['ganancia_neta']:.2f}"
            ))
    
    def actualizar_grafico_teorico(self, resultados):
        """Actualiza el gráfico de ganancias teóricas"""
        self.ax_teorico.clear()
        
        q_values = [res['q'] for res in resultados]
        ganancias = [res['ganancia_neta'] for res in resultados]
        
        bars = self.ax_teorico.bar(q_values, ganancias, color=['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6'])
        
        # Colorear la barra óptima
        max_index = ganancias.index(max(ganancias))
        bars[max_index].set_color('#27ae60')
        bars[max_index].set_edgecolor('black')
        bars[max_index].set_linewidth(2)
        
        # Añadir etiquetas
        for i, (bar, gan) in enumerate(zip(bars, ganancias)):
            height = bar.get_height()
            self.ax_teorico.text(bar.get_x() + bar.get_width()/2., height + 3,
                               f'${gan:.2f}', ha='center', va='bottom', fontweight='bold')
            
            if i == max_index:
                self.ax_teorico.text(bar.get_x() + bar.get_width()/2., height + 15,
                                   'ÓPTIMO', ha='center', va='bottom', 
                                   fontweight='bold', color='#27ae60', fontsize=11)
        
        self.ax_teorico.set_xlabel('Cantidad de Copias (Q)')
        self.ax_teorico.set_ylabel('Ganancia Neta Esperada ($)')
        self.ax_teorico.set_title('Ganancia Teórica por Cantidad de Copias', fontsize=14, fontweight='bold')
        self.ax_teorico.set_xticks(q_values)
        self.ax_teorico.grid(True, alpha=0.3, axis='y')
        
        self.canvas_teorico.draw()
    
    def simular_un_mes(self):
        """Simula un mes de operación (30 días)"""
        self.historial_dias = []
        
        # Inicializar acumuladores para cada cantidad
        acumuladores = {q: 0 for q in range(0, 5)}
        
        # Limpiar tabla
        for item in self.tree_simulacion.get_children():
            self.tree_simulacion.delete(item)
        
        for dia in range(1, self.dias_mes + 1):
            # Generar número aleatorio
            aleatorio = random.random()
            
            # Determinar demanda según intervalo
            demanda = 0
            for inicio, fin, valor in self.intervalos_demanda:
                if inicio <= aleatorio < fin:
                    demanda = valor
                    break
            
            # Calcular rentas para cada cantidad
            rentas = {}
            for q in range(0, 5):
                rentas_posibles = min(q, demanda)
                ingreso_dia = rentas_posibles * self.precio_renta
                acumuladores[q] += ingreso_dia
                rentas[q] = ingreso_dia
            
            # Guardar en historial
            self.historial_dias.append({
                'dia': dia,
                'aleatorio': aleatorio,
                'demanda': demanda,
                'rentas': rentas,
                'acumuladores': acumuladores.copy()
            })
            
            # Insertar en tabla (mostrar ingresos del día)
            self.tree_simulacion.insert('', tk.END, values=(
                dia,
                f"{aleatorio:.6f}",
                demanda,
                f"${rentas[1]:.0f}" if 1 in rentas else "$0",
                f"${rentas[2]:.0f}" if 2 in rentas else "$0",
                f"${rentas[3]:.0f}" if 3 in rentas else "$0",
                f"${rentas[4]:.0f}" if 4 in rentas else "$0"
            ))
        
        # Calcular ganancias finales para este mes simulado
        ganancias_mes = {}
        for q in range(0, 5):
            costo_compra = q * self.costo_compra
            total_rentas = acumuladores[q]
            valor_reventa = q * self.valor_reventa
            ganancia = total_rentas + valor_reventa - costo_compra
            ganancias_mes[q] = ganancia
        
        # Guardar esta simulación
        self.simulaciones_realizadas += 1
        for q in ganancias_mes:
            if q not in self.resultados_simulacion:
                self.resultados_simulacion[q] = []
            self.resultados_simulacion[q].append(ganancias_mes[q])
        
        # Actualizar tabla de resultados de simulación
        self.actualizar_resultados_simulacion()
        
        messagebox.showinfo("Simulación Completada", 
                          f"✅ Simulación de 1 mes completada.\n\n"
                          f"📊 Demanda promedio: {np.mean([d['demanda'] for d in self.historial_dias]):.2f}\n"
                          f"💰 Mejor opción este mes: {max(ganancias_mes, key=ganancias_mes.get)} copias")
        
        return ganancias_mes
    
    def simular_varios_meses(self, n_meses):
        """Simula varios meses de operación"""
        self.root.config(cursor="watch")
        self.root.update()
        
        try:
            for mes in range(n_meses):
                # Simular un mes
                ganancias_mes = self.simular_un_mes()
                
                # Actualizar cada 100 meses para no sobrecargar UI
                if mes % 100 == 0 and mes > 0:
                    self.root.update()
            
            # Actualizar recomendación después de todas las simulaciones
            self.actualizar_recomendacion()
            
            messagebox.showinfo("Simulación Masiva Completada", 
                              f"✅ Se simularon {n_meses} meses exitosamente.\n\n"
                              f"📊 Total de simulaciones: {self.simulaciones_realizadas}\n"
                              f"📈 Datos listos para análisis comparativo.")
        
        finally:
            self.root.config(cursor="")
    
    def ejecutar_simulacion(self):
        """Ejecuta la simulación con el número especificado de meses"""
        n_meses = self.n_simulaciones_var.get()
        if n_meses <= 0:
            messagebox.showwarning("Valor inválido", "El número de meses debe ser mayor a 0")
            return
        
        self.simular_varios_meses(n_meses)
    
    def actualizar_resultados_simulacion(self):
        """Actualiza la tabla de resultados de simulación"""
        # Limpiar tabla
        for item in self.tree_resultados_sim.get_children():
            self.tree_resultados_sim.delete(item)
        
        # Calcular estadísticas para cada cantidad
        for q in range(0, 5):
            if q in self.resultados_simulacion and self.resultados_simulacion[q]:
                ganancias = self.resultados_simulacion[q]
                promedio = np.mean(ganancias)
                minimo = np.min(ganancias)
                maximo = np.max(ganancias)
                desviacion = np.std(ganancias)
                
                self.tree_resultados_sim.insert('', tk.END, values=(
                    q,
                    f"${promedio:.2f}",
                    f"${minimo:.2f}",
                    f"${maximo:.2f}",
                    f"${desviacion:.2f}"
                ))
    
    def comparar_metodos(self):
        """Compara los resultados teóricos con los simulados"""
        if not self.resultados_teoricos:
            messagebox.showwarning("Faltan datos", "Primero ejecuta el cálculo teórico")
            return
        
        if not self.resultados_simulacion:
            messagebox.showwarning("Faltan datos", "Primero ejecuta algunas simulaciones")
            return
        
        # Limpiar tabla de comparación
        for item in self.tree_comparacion.get_children():
            self.tree_comparacion.delete(item)
        
        # Comparar para cada cantidad
        comparaciones = []
        for q in range(0, 5):
            teorico = self.resultados_teoricos.get(q, 0)
            
            if q in self.resultados_simulacion and self.resultados_simulacion[q]:
                simulado = np.mean(self.resultados_simulacion[q])
                diferencia = simulado - teorico
                diferencia_pct = (diferencia / teorico * 100) if teorico != 0 else 0
            else:
                simulado = 0
                diferencia = 0
                diferencia_pct = 0
            
            comparaciones.append({
                'q': q,
                'teorico': teorico,
                'simulado': simulado,
                'diferencia': diferencia,
                'diferencia_pct': diferencia_pct
            })
            
            # Insertar en tabla
            self.tree_comparacion.insert('', tk.END, values=(
                q,
                f"${teorico:.2f}",
                f"${simulado:.2f}",
                f"${diferencia:+.2f}",
                f"{diferencia_pct:+.1f}%"
            ))
        
        # Actualizar gráfico de comparación
        self.actualizar_grafico_comparacion(comparaciones)
        
        messagebox.showinfo("Comparación Completada", 
                          "✅ Comparación entre método teórico y simulación completada.\n\n"
                          "📊 Revisa la pestaña 'Comparación' para ver los resultados.")
    
    def actualizar_grafico_comparacion(self, comparaciones):
        """Actualiza el gráfico de comparación"""
        self.ax_comparacion.clear()
        
        q_values = [c['q'] for c in comparaciones]
        teoricos = [c['teorico'] for c in comparaciones]
        simulados = [c['simulado'] for c in comparaciones]
        
        x = np.arange(len(q_values))
        width = 0.35
        
        bars1 = self.ax_comparacion.bar(x - width/2, teoricos, width, label='Teórico', color='#3498db')
        bars2 = self.ax_comparacion.bar(x + width/2, simulados, width, label='Simulado', color='#e74c3c')
        
        # Añadir etiquetas
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                self.ax_comparacion.text(bar.get_x() + bar.get_width()/2., height + 2,
                                       f'${height:.0f}', ha='center', va='bottom', fontsize=9)
        
        self.ax_comparacion.set_xlabel('Cantidad de Copias (Q)')
        self.ax_comparacion.set_ylabel('Ganancia Neta ($)')
        self.ax_comparacion.set_title('Comparación: Ganancia Teórica vs Simulada', fontsize=14, fontweight='bold')
        self.ax_comparacion.set_xticks(x)
        self.ax_comparacion.set_xticklabels(q_values)
        self.ax_comparacion.legend()
        self.ax_comparacion.grid(True, alpha=0.3, axis='y')
        
        # Añadir línea de diferencia promedio
        if len(teoricos) > 0 and len(simulados) > 0:
            dif_promedio = np.mean([abs(t-s) for t, s in zip(teoricos, simulados)])
            self.ax_comparacion.axhline(y=0, color='black', linestyle='-', alpha=0.3)
            self.ax_comparacion.text(0.5, 0.95, f'Diferencia promedio: ${dif_promedio:.2f}',
                                   transform=self.ax_comparacion.transAxes, fontsize=10,
                                   verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        self.canvas_comparacion.draw()
    
    def actualizar_recomendacion(self):
        """Actualiza el panel de recomendación con los datos actuales"""
        if not self.resultados_teoricos and not self.resultados_simulacion:
            return
        
        # Determinar recomendación basada en método teórico
        if self.resultados_teoricos:
            mejor_q_teorico = max(self.resultados_teoricos, key=self.resultados_teoricos.get)
            ganancia_teorica = self.resultados_teoricos[mejor_q_teorico]
        else:
            mejor_q_teorico = None
            ganancia_teorica = 0
        
        # Determinar recomendación basada en simulación
        if self.resultados_simulacion:
            # Calcular promedio de ganancias para cada q
            promedios_sim = {}
            for q in self.resultados_simulacion:
                if self.resultados_simulacion[q]:
                    promedios_sim[q] = np.mean(self.resultados_simulacion[q])
            
            if promedios_sim:
                mejor_q_sim = max(promedios_sim, key=promedios_sim.get)
                ganancia_sim = promedios_sim[mejor_q_sim]
            else:
                mejor_q_sim = None
                ganancia_sim = 0
        else:
            mejor_q_sim = None
            ganancia_sim = 0
        
        # Construir texto de recomendación
        recomendacion_texto = "🎯 **RECOMENDACIÓN DE PEDIDO**\n\n"
        
        if mejor_q_teorico is not None:
            recomendacion_texto += f"**Método Teórico:**\n"
            recomendacion_texto += f"• Cantidad óptima: **{mejor_q_teorico} copias**\n"
            recomendacion_texto += f"• Ganancia esperada: **${ganancia_teorica:.2f}**\n\n"
        
        if mejor_q_sim is not None:
            recomendacion_texto += f"**Método de Simulación:**\n"
            recomendacion_texto += f"• Cantidad óptima: **{mejor_q_sim} copias**\n"
            recomendacion_texto += f"• Ganancia promedio: **${ganancia_sim:.2f}**\n\n"
        
        if mejor_q_teorico is not None and mejor_q_sim is not None:
            if mejor_q_teorico == mejor_q_sim:
                recomendacion_texto += f"✅ **CONSENSO:** Ambos métodos recomiendan pedir **{mejor_q_teorico} copias**\n"
            else:
                recomendacion_texto += f"⚠️ **DIFERENCIA:** Los métodos no coinciden\n"
                recomendacion_texto += f"   Considera más simulaciones para mayor precisión\n"
        
        self.recomendacion_var.set(recomendacion_texto)
        
        # Actualizar análisis marginal
        self.actualizar_analisis_marginal()
        
        # Actualizar resumen ejecutivo
        self.actualizar_resumen_ejecutivo(mejor_q_teorico, ganancia_teorica)
        
        # Actualizar gráfico de recomendación
        self.actualizar_grafico_recomendacion()
    
    def actualizar_analisis_marginal(self):
        """Actualiza el análisis marginal"""
        if not self.resultados_teoricos:
            return
        
        analisis_texto = "📊 **ANÁLISIS MARGINAL DE BENEFICIO/COSTO**\n\n"
        
        ganancias = [self.resultados_teoricos.get(q, 0) for q in range(0, 5)]
        
        for q in range(1, 5):
            beneficio_marginal = ganancias[q] - ganancias[q-1]
            costo_marginal = self.costo_compra - self.valor_reventa  # $25 - $5 = $20 neto por copia
            
            analisis_texto += f"**De {q-1} a {q} copias:**\n"
            analisis_texto += f"• Beneficio marginal: ${beneficio_marginal:.2f}\n"
            analisis_texto += f"• Costo marginal neto: ${costo_marginal:.2f}\n"
            
            if beneficio_marginal > costo_marginal:
                analisis_texto += f"• ✅ **VALE LA PENA** (Beneficio > Costo)\n"
            else:
                analisis_texto += f"• ❌ **NO VALE LA PENA** (Costo > Beneficio)\n"
            
            analisis_texto += "\n"
        
        self.analisis_marginal_var.set(analisis_texto)
    
    def actualizar_resumen_ejecutivo(self, mejor_q, ganancia):
        """Actualiza el resumen ejecutivo"""
        if mejor_q is None:
            return
        
        resumen_texto = "📋 **RESUMEN EJECUTIVO PARA LA GERENCIA**\n\n"
        
        resumen_texto += f"**Decisión Recomendada:** Pedir **{mejor_q} copias** de cada nueva película.\n\n"
        
        resumen_texto += f"**Justificación:**\n"
        resumen_texto += f"1. Maximiza la ganancia esperada (${ganancia:.2f} por película)\n"
        resumen_texto += f"2. Balance óptimo entre costos de inventario y pérdida de rentas\n"
        resumen_texto += f"3. Basado en análisis probabilístico de demanda histórica\n\n"
        
        resumen_texto += f"**Implicaciones Financieras:**\n"
        resumen_texto += f"• Inversión inicial: ${mejor_q * 25:.2f} por película\n"
        resumen_texto += f"• Retorno esperado: ${ganancia:.2f} por película\n"
        resumen_texto += f"• ROI esperado: {(ganancia/(mejor_q*25)*100 if mejor_q>0 else 0):.1f}%\n\n"
        
        resumen_texto += f"**Riesgos Considerados:**\n"
        resumen_texto += f"• Demanda variable según distribución probabilística\n"
        resumen_texto += f"• Pérdida de rentas por inventario insuficiente\n"
        resumen_texto += f"• Costo de mantener inventario no rentable\n"
        
        self.resumen_var.set(resumen_texto)
    
    def actualizar_grafico_recomendacion(self):
        """Actualiza el gráfico en el panel de recomendación"""
        self.ax_recomendacion.clear()
        
        if self.resultados_teoricos:
            q_values = list(range(0, 5))
            ganancias = [self.resultados_teoricos.get(q, 0) for q in q_values]
            
            bars = self.ax_recomendacion.bar(q_values, ganancias, color=['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6'])
            
            # Encontrar y destacar la óptima
            max_index = ganancias.index(max(ganancias))
            bars[max_index].set_color('#27ae60')
            bars[max_index].set_edgecolor('black')
            bars[max_index].set_linewidth(2)
            
            # Añadir línea de tendencia
            self.ax_recomendacion.plot(q_values, ganancias, 'k--', alpha=0.5, linewidth=1)
            
            # Añadir puntos de datos
            self.ax_recomendacion.scatter(q_values, ganancias, color='black', s=50, zorder=5)
            
            # Etiquetas
            for i, (bar, gan) in enumerate(zip(bars, ganancias)):
                height = bar.get_height()
                self.ax_recomendacion.text(bar.get_x() + bar.get_width()/2., height + 5,
                                         f'${gan:.0f}', ha='center', va='bottom', fontweight='bold')
                
                if i == max_index:
                    self.ax_recomendacion.text(bar.get_x() + bar.get_width()/2., height + 20,
                                             'RECOMENDADO', ha='center', va='bottom', 
                                             fontweight='bold', color='#27ae60', fontsize=12)
            
            self.ax_recomendacion.set_xlabel('Cantidad de Copias (Q)')
            self.ax_recomendacion.set_ylabel('Ganancia Neta Esperada ($)')
            self.ax_recomendacion.set_title('Análisis de Decisión Óptima', fontsize=14, fontweight='bold')
            self.ax_recomendacion.set_xticks(q_values)
            self.ax_recomendacion.grid(True, alpha=0.3, axis='y')
        
        self.canvas_recomendacion.draw()
    
    def limpiar_datos(self):
        """Limpia todos los datos"""
        respuesta = messagebox.askyesno("Limpiar Datos", 
                                       "¿Estás seguro de que quieres limpiar todos los datos?\n"
                                       "Se perderán todos los cálculos y simulaciones.")
        
        if respuesta:
            self.inicializar_datos()
            
            # Limpiar tablas
            for tree in [self.tree_teorico, self.tree_simulacion, 
                        self.tree_resultados_sim, self.tree_comparacion]:
                for item in tree.get_children():
                    tree.delete(item)
            
            # Limpiar gráficos
            for ax in [self.ax_teorico, self.ax_comparacion, self.ax_recomendacion]:
                ax.clear()
            
            self.canvas_teorico.draw()
            self.canvas_comparacion.draw()
            self.canvas_recomendacion.draw()
            
            # Limpiar recomendación
            self.recomendacion_var.set("Datos limpiados. Ejecuta cálculos para nueva recomendación.")
            self.analisis_marginal_var.set("")
            self.resumen_var.set("")
            
            messagebox.showinfo("Datos Limpiados", "✅ Todos los datos han sido limpiados.")
    
    def exportar_resultados(self):
        """Exporta los resultados a un archivo CSV"""
        if not self.resultados_teoricos and not self.resultados_simulacion:
            messagebox.showwarning("Sin Datos", "No hay datos para exportar.")
            return
        
        # Crear DataFrame con resultados
        data = []
        for q in range(0, 5):
            row = {'Cantidad_Copias': q}
            
            if self.resultados_teoricos:
                row['Ganancia_Teorica'] = self.resultados_teoricos.get(q, 0)
            
            if self.resultados_simulacion and q in self.resultados_simulacion:
                ganancias = self.resultados_simulacion[q]
                if ganancias:
                    row['Ganancia_Simulada_Promedio'] = np.mean(ganancias)
                    row['Ganancia_Simulada_Min'] = np.min(ganancias)
                    row['Ganancia_Simulada_Max'] = np.max(ganancias)
                    row['Ganancia_Simulada_Desv'] = np.std(ganancias)
                    row['Num_Simulaciones'] = len(ganancias)
            
            data.append(row)
        
        df = pd.DataFrame(data)
        
        # Mostrar resumen
        messagebox.showinfo("Exportar Resultados", 
                          f"📊 **Resultados listos para exportar:**\n\n"
                          f"• Cálculos teóricos: {'Sí' if self.resultados_teoricos else 'No'}\n"
                          f"• Simulaciones realizadas: {self.simulaciones_realizadas}\n"
                          f"• Mejor opción teórica: {max(self.resultados_teoricos, key=self.resultados_teoricos.get) if self.resultados_teoricos else 'N/A'}\n\n"
                          f"Para guardar en CSV: df.to_csv('resultados_videotienda.csv', index=False)")
        
        return df
    
    def ejecutar(self):
        """Inicia la aplicación"""
        self.root.mainloop()

# ==================== EJECUCIÓN ====================
if __name__ == "__main__":
    print("="*70)
    print("SIMULADOR DE VIDEO TIENDA - ANÁLISIS DE INVENTARIO ÓPTIMO")
    print("="*70)
    print("Problema: First-Run Videos, Inc.")
    print("Objetivo: Determinar cantidad óptima de copias a pedir (0-4)")
    print("Métodos: Cálculo teórico + Simulación Monte Carlo")
    print("="*70)
    
    app = SimuladorVideoTienda()
    app.ejecutar()