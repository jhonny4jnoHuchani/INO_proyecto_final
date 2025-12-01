"""
SIMULADOR DE LOTERÍA - INVESTIGACIÓN OPERATIVA
Análisis de factibilidad económica para lotería instantánea
Versión Mejorada con Pestañas y Gráficos Expandidos
"""
import tkinter as tk
from tkinter import ttk, messagebox
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from collections import defaultdict
import pandas as pd

class SimuladorLoteria:
    """
    Clase principal que maneja la simulación de la lotería
    y la interfaz gráfica para análisis de factibilidad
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
        self.root.title("Simulador de Lotería - Análisis IO")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f5f6fa')
        
    def inicializar_datos(self):
        """Inicializa variables y estructuras de datos para la simulación"""
        self.simulaciones = []
        self.resultados = {'gana_1': 0, 'gana_5': 0, 'pierde': 0}
        self.jugadas_totales = 0
        self.premio_total = 0
        self.historial_premios = []
        self.historial_jugadas = []
        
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
        
        titulo = ttk.Label(titulo_frame, text="ANÁLISIS DE FACTIBILIDAD - LOTERÍA INSTANTÁNEA", 
                          style='Title.TLabel')
        titulo.pack()
        
        descripcion = ttk.Label(titulo_frame, 
                               text="Cada tarjeta tiene 3 filas. En cada fila: [$1 | $5]. Jugador raspa UNA casilla por fila. Gana si los 3 números son iguales.",
                               font=('Arial', 10), foreground='#7f8c8d')
        descripcion.pack(pady=5)
        
    def crear_panel_control(self):
        """Crea el panel con botones y controles de simulación"""
        frame_control = ttk.LabelFrame(self.root, text="Controles de Simulación")
        frame_control.pack(pady=10, fill='x', padx=20)
        
        # Primera fila de botones
        btn_frame1 = ttk.Frame(frame_control)
        btn_frame1.pack(pady=10)
        
        btn_jugada = ttk.Button(btn_frame1, text="🎲 Simular 1 Jugada", 
                               command=self.simular_una_jugada)
        btn_jugada.pack(side='left', padx=5)
        
        btn_100 = ttk.Button(btn_frame1, text="📊 Simular 100 Jugadas", 
                            command=lambda: self.simular_masivo(100))
        btn_100.pack(side='left', padx=5)
        
        btn_1000 = ttk.Button(btn_frame1, text="📈 Simular 1,000 Jugadas", 
                             command=lambda: self.simular_masivo(1000))
        btn_1000.pack(side='left', padx=5)
        
        btn_10000 = ttk.Button(btn_frame1, text="📊 Simular 10,000 Jugadas", 
                              command=lambda: self.simular_masivo(10000))
        btn_10000.pack(side='left', padx=5)
        
        # Segunda fila de botones
        btn_frame2 = ttk.Frame(frame_control)
        btn_frame2.pack(pady=5)
        
        btn_limpiar = ttk.Button(btn_frame2, text="🔄 Limpiar Datos", 
                                command=self.limpiar_datos)
        btn_limpiar.pack(side='left', padx=5)
        
        btn_exportar = ttk.Button(btn_frame2, text="💾 Exportar Datos", 
                                 command=self.exportar_datos)
        btn_exportar.pack(side='left', padx=5)
        
        # Panel de configuración de precio
        precio_frame = ttk.Frame(frame_control)
        precio_frame.pack(pady=10)
        
        ttk.Label(precio_frame, text="💰 Precio por tarjeta: $", 
                 font=('Arial', 10, 'bold')).pack(side='left')
        
        self.precio_var = tk.DoubleVar(value=1.0)
        
        # Slider para ajustar precio
        slider_frame = ttk.Frame(precio_frame)
        slider_frame.pack(side='left', padx=10)
        
        precio_slider = tk.Scale(slider_frame, from_=0.5, to=2.0, resolution=0.05, 
                                orient='horizontal', variable=self.precio_var,
                                length=200, bg='#f5f6fa', highlightthickness=0)
        precio_slider.pack()
        
        # Entry para precio exacto
        precio_entry = ttk.Entry(precio_frame, textvariable=self.precio_var, 
                                width=8, font=('Arial', 10, 'bold'))
        precio_entry.pack(side='left', padx=5)
        
        btn_analizar = ttk.Button(precio_frame, text="📊 Analizar Precio", 
                                 command=self.analizar_precio_actual)
        btn_analizar.pack(side='left', padx=10)
        
    def crear_notebook_pestanas(self):
        """Crea un notebook con pestañas para organizar la información"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Pestaña 1: Simulación en Vivo
        self.frame_simulacion = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_simulacion, text="🎮 Simulación en Vivo")
        self.crear_panel_simulacion()
        
        # Pestaña 2: Resultados y Estadísticas
        self.frame_resultados = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_resultados, text="📊 Resultados")
        self.crear_panel_resultados()
        
        # Pestaña 3: Análisis Teórico
        self.frame_teorico = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_teorico, text="📚 Análisis Teórico")
        self.crear_panel_teorico()
        
        # Pestaña 4: Análisis de Precios
        self.frame_analisis = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_analisis, text="💰 Análisis de Precios")
        self.crear_panel_analisis()
        
        # Pestaña 5: Historial y Gráficos
        self.frame_historial = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_historial, text="📈 Historial y Gráficos")
        self.crear_panel_historial()
        
    def crear_panel_simulacion(self):
        """Crea el área que muestra la simulación visual de tarjetas"""
        # Frame principal con scroll
        main_frame = ttk.Frame(self.frame_simulacion)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Canvas para scroll
        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Tarjeta de lotería
        tarjeta_frame = ttk.LabelFrame(self.scrollable_frame, text="Tarjeta Actual", padding=20)
        tarjeta_frame.pack(pady=10, fill='x', padx=20)
        
        self.canvas_sim = tk.Canvas(tarjeta_frame, width=500, height=200, bg='white', 
                                   relief='solid', bd=2, highlightthickness=0)
        self.canvas_sim.pack(pady=10)
        
        # Resultado de la jugada actual
        self.resultado_var = tk.StringVar(value="Presiona 'Simular 1 Jugada' para comenzar")
        resultado_label = ttk.Label(self.scrollable_frame, textvariable=self.resultado_var, 
                                   font=('Arial', 12, 'bold'), foreground='#2c3e50')
        resultado_label.pack(pady=10)
        
        # Últimas jugadas
        self.jugadas_frame = ttk.LabelFrame(self.scrollable_frame, text="Últimas 10 Jugadas", padding=10)
        self.jugadas_frame.pack(pady=10, fill='x', padx=20)
        
        self.text_jugadas = tk.Text(self.jugadas_frame, height=8, width=70, 
                                   font=('Consolas', 9), bg='#f8f9fa')
        self.text_jugadas.pack()
        
    def crear_panel_resultados(self):
        """Crea el panel que muestra resultados numéricos y análisis"""
        main_frame = ttk.Frame(self.frame_resultados)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame para resultados en grid
        resultados_grid = ttk.Frame(main_frame)
        resultados_grid.pack(pady=20, padx=20)
        
        # Estadísticas principales
        stats_frame = ttk.LabelFrame(resultados_grid, text="Estadísticas Principales", padding=20)
        stats_frame.grid(row=0, column=0, columnspan=2, sticky='ew', pady=10)
        
        # Jugadas totales
        row = 0
        ttk.Label(stats_frame, text="🎯 Jugadas totales:", 
                 font=('Arial', 11, 'bold')).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.jugadas_var = tk.StringVar(value="0")
        ttk.Label(stats_frame, textvariable=self.jugadas_var, 
                 style='Result.TLabel', font=('Arial', 12)).grid(row=row, column=1, sticky='w', padx=10)
        
        # Premio promedio
        row += 1
        ttk.Label(stats_frame, text="💰 Premio promedio:", 
                 font=('Arial', 11, 'bold')).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.premio_promedio_var = tk.StringVar(value="$0.00")
        ttk.Label(stats_frame, textvariable=self.premio_promedio_var, 
                 style='Result.TLabel', font=('Arial', 12)).grid(row=row, column=1, sticky='w', padx=10)
        
        # Distribución de resultados
        dist_frame = ttk.LabelFrame(resultados_grid, text="Distribución de Resultados", padding=20)
        dist_frame.grid(row=1, column=0, columnspan=2, sticky='ew', pady=10)
        
        row = 0
        ttk.Label(dist_frame, text="✅ Gana $1:", 
                 font=('Arial', 11)).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.gana1_var = tk.StringVar(value="0 (0%)")
        ttk.Label(dist_frame, textvariable=self.gana1_var, 
                 font=('Arial', 11)).grid(row=row, column=1, sticky='w', padx=10)
        
        row += 1
        ttk.Label(dist_frame, text="✅ Gana $5:", 
                 font=('Arial', 11)).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.gana5_var = tk.StringVar(value="0 (0%)")
        ttk.Label(dist_frame, textvariable=self.gana5_var, 
                 font=('Arial', 11)).grid(row=row, column=1, sticky='w', padx=10)
        
        row += 1
        ttk.Label(dist_frame, text="❌ Pierde:", 
                 font=('Arial', 11)).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.pierde_var = tk.StringVar(value="0 (0%)")
        ttk.Label(dist_frame, textvariable=self.pierde_var, 
                 font=('Arial', 11)).grid(row=row, column=1, sticky='w', padx=10)
        
        # Gráfico de distribución
        self.fig_dist, self.ax_dist = plt.subplots(figsize=(6, 4))
        self.canvas_dist = FigureCanvasTkAgg(self.fig_dist, master=resultados_grid)
        self.canvas_dist.get_tk_widget().grid(row=0, column=2, rowspan=2, padx=20, pady=10)
        
    def crear_panel_teorico(self):
        """Crea el panel con cálculos teóricos exactos"""
        main_frame = ttk.Frame(self.frame_teorico)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame para cálculos teóricos
        teorico_frame = ttk.Frame(main_frame)
        teorico_frame.pack(pady=20, padx=20, fill='x')
        
        # Título
        ttk.Label(teorico_frame, text="CÁLCULOS TEÓRICOS EXACTOS", 
                 font=('Arial', 14, 'bold'), foreground='#2c3e50').pack(pady=10)
        
        # Explicación
        explicacion = """
        Cada fila tiene 2 casillas: [$1 | $5]
        Jugador elige 1 casilla por fila (3 elecciones independientes)
        
        Espacio muestral total: 2³ = 8 posibles resultados
        
        Casos favorables:
        • Gana $1: (1,1,1) → 1 caso
        • Gana $5: (5,5,5) → 1 caso
        • Pierde: Cualquier otra combinación → 6 casos
        """
        
        ttk.Label(teorico_frame, text=explicacion, font=('Arial', 11), 
                 justify='left', foreground='#34495e').pack(pady=10)
        
        # Cálculos en tabla
        calc_frame = ttk.Frame(teorico_frame)
        calc_frame.pack(pady=20)
        
        # Probabilidades
        row = 0
        ttk.Label(calc_frame, text="📊 Probabilidad ganar $1:", 
                 font=('Arial', 11, 'bold')).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.prob1_var = tk.StringVar(value="1/8 = 12.5%")
        ttk.Label(calc_frame, textvariable=self.prob1_var, 
                 font=('Arial', 11)).grid(row=row, column=1, sticky='w', padx=10)
        
        row += 1
        ttk.Label(calc_frame, text="📊 Probabilidad ganar $5:", 
                 font=('Arial', 11, 'bold')).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.prob5_var = tk.StringVar(value="1/8 = 12.5%")
        ttk.Label(calc_frame, textvariable=self.prob5_var, 
                 font=('Arial', 11)).grid(row=row, column=1, sticky='w', padx=10)
        
        row += 1
        ttk.Label(calc_frame, text="📊 Probabilidad perder:", 
                 font=('Arial', 11, 'bold')).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.prob_pierde_var = tk.StringVar(value="6/8 = 75%")
        ttk.Label(calc_frame, textvariable=self.prob_pierde_var, 
                 font=('Arial', 11)).grid(row=row, column=1, sticky='w', padx=10)
        
        # Valor esperado
        row += 1
        ttk.Label(calc_frame, text="💰 VALOR ESPERADO TEÓRICO:", 
                 font=('Arial', 12, 'bold'), foreground='#e74c3c').grid(row=row, column=0, sticky='w', padx=10, pady=15)
        self.valor_esperado_var = tk.StringVar(value="$0.75")
        ttk.Label(calc_frame, textvariable=self.valor_esperado_var, 
                 font=('Arial', 14, 'bold'), foreground='#27ae60').grid(row=row, column=1, sticky='w', padx=10)
        
        # Fórmula
        formula_frame = ttk.LabelFrame(teorico_frame, text="Fórmula del Valor Esperado", padding=10)
        formula_frame.pack(pady=20, fill='x')
        
        formula_text = "E(X) = ($1 × 1/8) + ($5 × 1/8) + ($0 × 6/8) = $0.75"
        ttk.Label(formula_frame, text=formula_text, font=('Arial', 12, 'bold'), 
                 foreground='#8e44ad').pack()
        
    def crear_panel_analisis(self):
        """Crea el panel para análisis de precios óptimos"""
        main_frame = ttk.Frame(self.frame_analisis)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame superior con análisis actual
        analisis_frame = ttk.Frame(main_frame)
        analisis_frame.pack(pady=10, fill='x', padx=20)
        
        self.analisis_var = tk.StringVar(value="Establece un precio y haz clic en 'Analizar Precio'")
        analisis_label = ttk.Label(analisis_frame, textvariable=self.analisis_var, 
                                  font=('Arial', 12), foreground='#2c3e50', justify='left')
        analisis_label.pack()
        
        # Gráfico de análisis de sensibilidad
        graf_frame = ttk.Frame(main_frame)
        graf_frame.pack(pady=20, fill='both', expand=True, padx=20)
        
        self.fig_analisis, self.ax_analisis = plt.subplots(figsize=(10, 5))
        self.canvas_analisis = FigureCanvasTkAgg(self.fig_analisis, master=graf_frame)
        self.canvas_analisis.get_tk_widget().pack(fill='both', expand=True)
        
        # Botón para expandir gráfico
        btn_expandir = ttk.Button(graf_frame, text="🖥️ Abrir Gráfico en Ventana Nueva", 
                                 command=self.abrir_grafico_completo)
        btn_expandir.pack(pady=10)
        
    def crear_panel_historial(self):
        """Crea el panel para historial y gráficos adicionales"""
        main_frame = ttk.Frame(self.frame_historial)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame con pestañas para diferentes gráficos
        notebook_graf = ttk.Notebook(main_frame)
        notebook_graf.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 1: Evolución del premio promedio
        frame_evolucion = ttk.Frame(notebook_graf)
        notebook_graf.add(frame_evolucion, text="📈 Evolución Premio")
        
        self.fig_evol, self.ax_evol = plt.subplots(figsize=(10, 5))
        self.canvas_evol = FigureCanvasTkAgg(self.fig_evol, master=frame_evolucion)
        self.canvas_evol.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 2: Histograma de premios
        frame_histograma = ttk.Frame(notebook_graf)
        notebook_graf.add(frame_histograma, text="📊 Histograma")
        
        self.fig_hist, self.ax_hist = plt.subplots(figsize=(10, 5))
        self.canvas_hist = FigureCanvasTkAgg(self.fig_hist, master=frame_histograma)
        self.canvas_hist.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 3: Tabla de datos
        frame_tabla = ttk.Frame(notebook_graf)
        notebook_graf.add(frame_tabla, text="📋 Datos Crudos")
        
        # Crear tabla con scroll
        tabla_frame = ttk.Frame(frame_tabla)
        tabla_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Treeview para mostrar datos
        columns = ('#', 'Números', 'Premio', 'Acumulado')
        self.tree = ttk.Treeview(tabla_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(tabla_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
    # ==================== MÉTODOS DE SIMULACIÓN ====================
    
    def simular_una_jugada(self):
        """
        Simula una sola jugada mostrando el proceso paso a paso
        Returns: resultado de la jugada (0, 1, o 5)
        """
        # Generar elecciones aleatorias del jugador
        elecciones = []
        valores_revelados = []
        
        for fila in range(3):
            # Jugador elige aleatoriamente una de las dos casillas (0 o 1)
            casilla_elegida = random.randint(0, 1)
            # La casilla no elegida tiene el valor opuesto
            if casilla_elegida == 0:
                valores_fila = [1, 5]  # Elige $1, la otra es $5
            else:
                valores_fila = [5, 1]  # Elige $5, la otra es $1
            elecciones.append(valores_fila)
            valores_revelados.append(valores_fila[0])
        
        # Determinar resultado
        if valores_revelados[0] == valores_revelados[1] == valores_revelados[2]:
            premio = valores_revelados[0]
            resultado_texto = f"🎉 ¡GANASTE ${premio}! (Números: {valores_revelados})"
        else:
            premio = 0
            resultado_texto = f"😞 Perdiste. Números: {valores_revelados}"
        
        # Actualizar datos
        self.jugadas_totales += 1
        self.premio_total += premio
        self.historial_premios.append(premio)
        self.historial_jugadas.append({
            'numeros': valores_revelados,
            'premio': premio,
            'acumulado': self.premio_total
        })
        
        if premio == 1:
            self.resultados['gana_1'] += 1
        elif premio == 5:
            self.resultados['gana_5'] += 1
        else:
            self.resultados['pierde'] += 1
        
        # Actualizar interfaz
        self.dibujar_tarjeta(elecciones)
        self.resultado_var.set(resultado_texto)
        self.actualizar_resultados()
        self.actualizar_historial_jugadas()
        self.actualizar_tabla_datos()
        
        return premio
    
    def simular_masivo(self, n_jugadas):
        """
        Simula múltiples jugadas para obtener datos estadísticos
        Args: n_jugadas - número de jugadas a simular
        """
        # Deshabilitar botones durante simulación masiva
        self.root.config(cursor="watch")
        self.root.update()
        
        try:
            for i in range(n_jugadas):
                self.simular_una_jugada()
                # Actualizar cada 100 jugadas para no sobrecargar la UI
                if i % 100 == 0:
                    self.root.update()
                    
            messagebox.showinfo("Simulación Completa", 
                              f"✅ Se simularon {n_jugadas:,} jugadas exitosamente.\n\n"
                              f"💰 Premio promedio: ${self.premio_total/self.jugadas_totales:.3f}\n"
                              f"🎯 Jugadas totales: {self.jugadas_totales:,}")
        
        finally:
            self.root.config(cursor="")
    
    def dibujar_tarjeta(self, elecciones):
        """
        Dibuja visualmente la tarjeta de lotería en el canvas
        Args: elecciones - lista con las elecciones de cada fila
        """
        self.canvas_sim.delete("all")
        
        # Dibujar fondo de tarjeta
        self.canvas_sim.create_rectangle(10, 10, 490, 190, fill="#ffffff", outline="#34495e", width=3)
        
        # Título de la tarjeta
        self.canvas_sim.create_text(250, 30, text="TARJETA DE LOTERÍA", 
                                   font=('Arial', 14, 'bold'), fill="#2c3e50")
        
        # Dibujar las 3 filas
        for i, fila in enumerate(elecciones):
            y_pos = 60 + i * 40
            
            # Etiqueta de fila
            self.canvas_sim.create_text(30, y_pos + 15, text=f"Fila {i+1}:", 
                                       font=('Arial', 11), fill="#7f8c8d", anchor='w')
            
            # Casilla revelada (la que raspa el jugador)
            self.canvas_sim.create_rectangle(80, y_pos, 180, y_pos + 30, 
                                           fill="#3498db", outline="#2980b9", width=2)
            self.canvas_sim.create_text(130, y_pos + 15, text=f"${fila[0]}", 
                                       font=('Arial', 14, 'bold'), fill="white")
            
            # Texto "RASPADA"
            self.canvas_sim.create_text(130, y_pos - 10, text="RASPADA", 
                                       font=('Arial', 8, 'bold'), fill="#3498db")
            
            # Separador
            self.canvas_sim.create_text(210, y_pos + 15, text="vs", 
                                       font=('Arial', 10), fill="#95a5a6")
            
            # Casilla oculta
            self.canvas_sim.create_rectangle(230, y_pos, 330, y_pos + 30, 
                                           fill="#bdc3c7", outline="#7f8c8d", width=2)
            self.canvas_sim.create_text(280, y_pos + 15, text="?", 
                                       font=('Arial', 14, 'bold'), fill="#2c3e50")
            
            # Texto "OCULTA"
            self.canvas_sim.create_text(280, y_pos - 10, text="OCULTA", 
                                       font=('Arial', 8, 'bold'), fill="#7f8c8d")
            
            # Separador entre filas
            if i < 2:
                self.canvas_sim.create_line(50, y_pos + 35, 400, y_pos + 35, 
                                          fill="#ecf0f1", width=2)
    
    def actualizar_resultados(self):
        """Actualiza todos los widgets con los resultados actuales"""
        # Estadísticas básicas
        self.jugadas_var.set(f"{self.jugadas_totales:,}")
        
        if self.jugadas_totales > 0:
            premio_promedio = self.premio_total / self.jugadas_totales
            self.premio_promedio_var.set(f"${premio_promedio:.3f}")
            
            # Distribución porcentual
            total = self.jugadas_totales
            gana1_pct = (self.resultados['gana_1'] / total) * 100
            gana5_pct = (self.resultados['gana_5'] / total) * 100
            pierde_pct = (self.resultados['pierde'] / total) * 100
            
            self.gana1_var.set(f"{self.resultados['gana_1']} ({gana1_pct:.1f}%)")
            self.gana5_var.set(f"{self.resultados['gana_5']} ({gana5_pct:.1f}%)")
            self.pierde_var.set(f"{self.resultados['pierde']} ({pierde_pct:.1f}%)")
            
            # Actualizar gráfico de distribución
            self.actualizar_grafico_distribucion()
            
            # Actualizar gráfico de evolución
            self.actualizar_grafico_evolucion()
            
            # Actualizar histograma
            self.actualizar_histograma()
    
    def actualizar_historial_jugadas(self):
        """Actualiza el texto con las últimas jugadas"""
        self.text_jugadas.delete(1.0, tk.END)
        
        # Mostrar las últimas 10 jugadas (o menos si no hay suficientes)
        inicio = max(0, len(self.historial_jugadas) - 10)
        for i, jugada in enumerate(self.historial_jugadas[inicio:], inicio + 1):
            numeros = jugada['numeros']
            premio = jugada['premio']
            if premio > 0:
                self.text_jugadas.insert(tk.END, f"Jugada {i}: {numeros} → 🎉 GANASTE ${premio}\n")
            else:
                self.text_jugadas.insert(tk.END, f"Jugada {i}: {numeros} → 😞 Perdiste\n")
    
    def actualizar_tabla_datos(self):
        """Actualiza la tabla Treeview con los datos"""
        # Limpiar tabla existente
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Insertar nuevos datos (últimos 50)
        inicio = max(0, len(self.historial_jugadas) - 50)
        for i, jugada in enumerate(self.historial_jugadas[inicio:], inicio + 1):
            numeros_str = str(jugada['numeros'])
            premio_str = f"${jugada['premio']}" if jugada['premio'] > 0 else "$0"
            acumulado_str = f"${jugada['acumulado']:.2f}"
            self.tree.insert('', tk.END, values=(i, numeros_str, premio_str, acumulado_str))
    
    def actualizar_grafico_distribucion(self):
        """Actualiza el gráfico de distribución de resultados"""
        self.ax_dist.clear()
        
        labels = ['Gana $1', 'Gana $5', 'Pierde']
        valores = [self.resultados['gana_1'], self.resultados['gana_5'], self.resultados['pierde']]
        colores = ['#2ecc71', '#3498db', '#e74c3c']
        
        self.ax_dist.pie(valores, labels=labels, colors=colores, autopct='%1.1f%%',
                        startangle=90, shadow=True)
        self.ax_dist.set_title('Distribución de Resultados', fontsize=14, fontweight='bold')
        
        self.canvas_dist.draw()
    
    def actualizar_grafico_evolucion(self):
        """Actualiza el gráfico de evolución del premio promedio"""
        self.ax_evol.clear()
        
        if len(self.historial_premios) > 0:
            # Calcular premio promedio acumulado
            promedios = []
            suma_acumulada = 0
            for i, premio in enumerate(self.historial_premios, 1):
                suma_acumulada += premio
                promedios.append(suma_acumulada / i)
            
            self.ax_evol.plot(range(1, len(promedios) + 1), promedios, 
                             linewidth=2, color='#3498db', alpha=0.7)
            self.ax_evol.axhline(y=0.75, color='green', linestyle='--', 
                                alpha=0.5, label='Valor Teórico ($0.75)')
            
            # Suavizar línea para mejor visualización
            if len(promedios) > 10:
                window = max(1, len(promedios) // 50)
                suavizado = np.convolve(promedios, np.ones(window)/window, mode='valid')
                self.ax_evol.plot(range(window, len(suavizado) + window), suavizado, 
                                 linewidth=3, color='#e74c3c', alpha=0.9, label='Tendencia')
            
            self.ax_evol.set_xlabel('Número de Jugadas')
            self.ax_evol.set_ylabel('Premio Promedio ($)')
            self.ax_evol.set_title('Evolución del Premio Promedio', fontsize=14, fontweight='bold')
            self.ax_evol.grid(True, alpha=0.3)
            self.ax_evol.legend()
            self.ax_evol.set_xlim(left=1)
        
        self.canvas_evol.draw()
    
    def actualizar_histograma(self):
        """Actualiza el histograma de premios"""
        self.ax_hist.clear()
        
        if len(self.historial_premios) > 0:
            # Crear histograma
            bins = [-0.5, 0.5, 1.5, 5.5]
            self.ax_hist.hist(self.historial_premios, bins=bins, edgecolor='black', 
                             color='#3498db', alpha=0.7, rwidth=0.8)
            
            self.ax_hist.set_xlabel('Premio ($)')
            self.ax_hist.set_ylabel('Frecuencia')
            self.ax_hist.set_title('Distribución de Premios', fontsize=14, fontweight='bold')
            self.ax_hist.set_xticks([0, 1, 5])
            self.ax_hist.grid(True, alpha=0.3, axis='y')
            
            # Agregar etiquetas de conteo
            for i, valor in enumerate([0, 1, 5]):
                conteo = list(self.historial_premios).count(valor)
                self.ax_hist.text(valor, conteo + max(self.historial_premios)/50, 
                                 str(conteo), ha='center', va='bottom', 
                                 fontweight='bold', fontsize=10)
        
        self.canvas_hist.draw()
    
    def analizar_precio_actual(self):
        """Analiza la rentabilidad con el precio actual de tarjeta"""
        precio = self.precio_var.get()
        
        if self.jugadas_totales == 0:
            messagebox.showwarning("Sin Datos", "⚠️ Primero ejecuta algunas simulaciones")
            return
        
        premio_promedio_sim = self.premio_total / self.jugadas_totales
        premio_promedio_teorico = 0.75  # $1*(1/8) + $5*(1/8) = $0.75
        
        ganancia_sim = precio - premio_promedio_sim
        ganancia_teorica = precio - premio_promedio_teorico
        
        analisis_texto = (
            f"📊 ANÁLISIS CON PRECIO: ${precio:.2f}\n\n"
            f"• 🎯 Valor esperado teórico: ${premio_promedio_teorico:.3f}\n"
            f"• 📈 Premio promedio simulado: ${premio_promedio_sim:.3f}\n"
            f"• 💰 Ganancia esperada teórica: ${ganancia_teorica:.3f} por tarjeta\n"
            f"• 📊 Ganancia esperada simulada: ${ganancia_sim:.3f} por tarjeta\n\n"
        )
        
        if ganancia_teorica > 0:
            analisis_texto += f"✅ RECOMENDACIÓN: El precio de ${precio:.2f} es RENTABLE\n"
            analisis_texto += f"   Ganancia esperada: ${ganancia_teorica:.3f} por tarjeta\n"
            analisis_texto += f"   Con 1,000 tarjetas: ${ganancia_teorica * 1000:.2f}"
        else:
            analisis_texto += f"❌ RECOMENDACIÓN: El precio de ${precio:.2f} NO es rentable\n"
            analisis_texto += f"   Precio mínimo recomendado: $0.80\n"
            analisis_texto += f"   Con precio de $0.80: Ganancia = $0.05 por tarjeta"
        
        self.analisis_var.set(analisis_texto)
        self.actualizar_grafico_analisis()
    
    def actualizar_grafico_analisis(self):
        """Actualiza el gráfico de análisis de sensibilidad de precios"""
        self.ax_analisis.clear()
        
        # Generar curva de ganancia teórica
        precios = np.linspace(0.5, 2.0, 100)
        ganancias = precios - 0.75  # Valor esperado teórico
        
        self.ax_analisis.plot(precios, ganancias, 'b-', linewidth=3, label='Ganancia Teórica', alpha=0.8)
        self.ax_analisis.fill_between(precios, ganancias, where=(ganancias > 0), 
                                     color='green', alpha=0.2, label='Zona Rentable')
        self.ax_analisis.fill_between(precios, ganancias, where=(ganancias < 0), 
                                     color='red', alpha=0.2, label='Zona No Rentable')
        
        self.ax_analisis.axhline(y=0, color='red', linestyle='--', alpha=0.7, 
                                linewidth=2, label='Punto de Equilibrio')
        self.ax_analisis.axvline(x=0.75, color='green', linestyle='--', alpha=0.7, 
                                linewidth=2, label='Valor Esperado ($0.75)')
        
        # Marcar precio actual
        precio_actual = self.precio_var.get()
        ganancia_actual = precio_actual - 0.75
        
        # Punto del precio actual
        self.ax_analisis.plot(precio_actual, ganancia_actual, 'ro', markersize=10, 
                             markeredgecolor='black', markeredgewidth=2, 
                             label=f'Precio Actual (${precio_actual:.2f})')
        
        # Línea punteada al eje
        self.ax_analisis.plot([precio_actual, precio_actual], [0, ganancia_actual], 
                             'r--', alpha=0.5)
        self.ax_analisis.plot([0.5, precio_actual], [ganancia_actual, ganancia_actual], 
                             'r--', alpha=0.5)
        
        self.ax_analisis.set_xlabel('Precio de Tarjeta ($)', fontsize=12)
        self.ax_analisis.set_ylabel('Ganancia Esperada por Tarjeta ($)', fontsize=12)
        self.ax_analisis.set_title('Análisis de Sensibilidad - Rentabilidad vs Precio', 
                                  fontsize=14, fontweight='bold')
        self.ax_analisis.grid(True, alpha=0.3)
        self.ax_analisis.legend(loc='upper left', fontsize=10)
        self.ax_analisis.set_xlim([0.5, 2.0])
        
        self.canvas_analisis.draw()
    
    def abrir_grafico_completo(self):
        """Abre el gráfico de análisis en una ventana nueva y más grande"""
        nueva_ventana = tk.Toplevel(self.root)
        nueva_ventana.title("Análisis de Sensibilidad - Vista Ampliada")
        nueva_ventana.geometry("1000x700")
        
        # Crear gráfico grande
        fig_grande, ax_grande = plt.subplots(figsize=(12, 8))
        
        # Generar curva de ganancia teórica
        precios = np.linspace(0.5, 2.0, 200)
        ganancias = precios - 0.75
        
        ax_grande.plot(precios, ganancias, 'b-', linewidth=4, label='Ganancia Teórica', alpha=0.8)
        ax_grande.fill_between(precios, ganancias, where=(ganancias > 0), 
                              color='green', alpha=0.3, label='Zona Rentable')
        ax_grande.fill_between(precios, ganancias, where=(ganancias < 0), 
                              color='red', alpha=0.3, label='Zona No Rentable')
        
        ax_grande.axhline(y=0, color='red', linestyle='--', alpha=0.7, 
                         linewidth=3, label='Punto de Equilibrio')
        ax_grande.axvline(x=0.75, color='green', linestyle='--', alpha=0.7, 
                         linewidth=3, label='Valor Esperado ($0.75)')
        
        # Marcar precio actual
        precio_actual = self.precio_var.get()
        ganancia_actual = precio_actual - 0.75
        
        ax_grande.plot(precio_actual, ganancia_actual, 'ro', markersize=15, 
                      markeredgecolor='black', markeredgewidth=3, 
                      label=f'Precio Actual (${precio_actual:.2f})')
        
        # Texto con información
        info_text = f'Precio: ${precio_actual:.2f}\nGanancia: ${ganancia_actual:.3f} por tarjeta'
        ax_grande.annotate(info_text, xy=(precio_actual, ganancia_actual),
                          xytext=(precio_actual + 0.1, ganancia_actual + 0.1),
                          fontsize=12, fontweight='bold',
                          arrowprops=dict(arrowstyle='->', color='black', alpha=0.7))
        
        ax_grande.set_xlabel('Precio de Tarjeta ($)', fontsize=14)
        ax_grande.set_ylabel('Ganancia Esperada por Tarjeta ($)', fontsize=14)
        ax_grande.set_title('ANÁLISIS DE SENSIBILIDAD - RENTABILIDAD', 
                           fontsize=16, fontweight='bold', pad=20)
        ax_grande.grid(True, alpha=0.3, linestyle='--')
        ax_grande.legend(loc='upper left', fontsize=12)
        ax_grande.set_xlim([0.5, 2.0])
        
        # Añadir cuadrícula secundaria
        ax_grande.grid(True, which='minor', alpha=0.2, linestyle=':')
        
        # Canvas en la nueva ventana
        canvas_grande = FigureCanvasTkAgg(fig_grande, master=nueva_ventana)
        canvas_grande.draw()
        canvas_grande.get_tk_widget().pack(fill='both', expand=True, padx=20, pady=20)
        
        # Botón para cerrar
        ttk.Button(nueva_ventana, text="Cerrar", 
                  command=nueva_ventana.destroy).pack(pady=10)
    
    def limpiar_datos(self):
        """Limpia todos los datos de simulación"""
        respuesta = messagebox.askyesno("Limpiar Datos", 
                                       "¿Estás seguro de que quieres limpiar todos los datos?\n"
                                       "Se perderá todo el historial de simulaciones.")
        
        if respuesta:
            self.inicializar_datos()
            self.actualizar_resultados()
            self.actualizar_historial_jugadas()
            self.actualizar_tabla_datos()
            self.resultado_var.set("Datos limpiados. Presiona 'Simular 1 Jugada' para comenzar")
            messagebox.showinfo("Datos Limpiados", "✅ Todos los datos han sido limpiados.")
    
    def exportar_datos(self):
        """Exporta los datos a un archivo CSV"""
        if self.jugadas_totales == 0:
            messagebox.showwarning("Sin Datos", "No hay datos para exportar.")
            return
        
        # Crear DataFrame con los datos
        data = {
            'Jugada': range(1, len(self.historial_premios) + 1),
            'Premio': self.historial_premios,
            'Acumulado': np.cumsum(self.historial_premios),
            'Promedio_Acumulado': np.cumsum(self.historial_premios) / np.arange(1, len(self.historial_premios) + 1)
        }
        
        df = pd.DataFrame(data)
        
        # Mostrar mensaje de éxito
        messagebox.showinfo("Exportar Datos", 
                          f"📊 Datos listos para exportar:\n\n"
                          f"• Total de jugadas: {self.jugadas_totales:,}\n"
                          f"• Premio total: ${self.premio_total:.2f}\n"
                          f"• Premio promedio: ${self.premio_total/self.jugadas_totales:.3f}\n\n"
                          f"Los datos se han preparado en memoria.\n"
                          f"Para guardar en archivo, usar: df.to_csv('datos_loteria.csv')")
        
        # También mostrar resumen en consola
        print("\n" + "="*60)
        print("RESUMEN DE SIMULACIÓN")
        print("="*60)
        print(f"Jugadas totales: {self.jugadas_totales:,}")
        print(f"Gana $1: {self.resultados['gana_1']} ({self.resultados['gana_1']/self.jugadas_totales*100:.1f}%)")
        print(f"Gana $5: {self.resultados['gana_5']} ({self.resultados['gana_5']/self.jugadas_totales*100:.1f}%)")
        print(f"Pierde: {self.resultados['pierde']} ({self.resultados['pierde']/self.jugadas_totales*100:.1f}%)")
        print(f"Premio promedio: ${self.premio_total/self.jugadas_totales:.3f}")
        print("="*60)
        
        return df
    
    def ejecutar(self):
        """Inicia la aplicación"""
        # Calcular valores teóricos iniciales
        self.actualizar_grafico_analisis()
        self.root.mainloop()

# ==================== EJECUCIÓN ====================
if __name__ == "__main__":
    print("="*60)
    print("INICIANDO SIMULADOR DE LOTERÍA - INVESTIGACIÓN OPERATIVA")
    print("="*60)
    print("🎮 Controles: Simular jugadas individuales o masivas")
    print("📊 Análisis: Ver resultados teóricos vs simulados")
    print("💰 Optimización: Encontrar precio mínimo rentable")
    print("="*60)
    
    app = SimuladorLoteria()
    app.ejecutar()