import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
import pandas as pd
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from collections import defaultdict, deque
import threading
import time
import math

class SimulacionColasAutobuses:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulación de Colas - RTA Autobuses")
        self.root.geometry("1400x850")
        
        # Parámetros del problema (según las fotos)
        self.tasa_llegadas = 0.5  # λ = 0.5 clientes/minuto
        self.media_retraso = 4    # μ = 4 minutos
        self.desviacion_retraso = 1  # σ = 1 minuto
        self.frecuencia_actual = 20  # minutos entre autobuses
        self.frecuencia_propuesta = 15  # minutos entre autobuses
        
        # Variables de simulación
        self.simulando = False
        self.resultados_actual = {}
        self.resultados_propuesto = {}
        self.datos_simulacion_actual = []
        self.datos_simulacion_propuesto = []
        self.tabla_simulacion = []
        
        # Para transformada inversa normal (tabla Z simplificada)
        self.tabla_z = self.crear_tabla_z()
        
        self.setup_ui()
    
    def crear_tabla_z(self):
        """Crea una tabla Z simplificada para transformada inversa"""
        # Valores comunes de Z para probabilidades
        tabla = {
            0.0000: -3.9, 0.0001: -3.7, 0.0002: -3.5, 0.0003: -3.4, 0.0004: -3.3,
            0.0005: -3.2, 0.0007: -3.1, 0.0010: -3.0, 0.0013: -2.9, 0.0019: -2.8,
            0.0026: -2.7, 0.0035: -2.6, 0.0047: -2.5, 0.0062: -2.4, 0.0082: -2.3,
            0.0107: -2.2, 0.0139: -2.1, 0.0179: -2.0, 0.0228: -1.9, 0.0287: -1.8,
            0.0359: -1.7, 0.0446: -1.6, 0.0548: -1.5, 0.0668: -1.4, 0.0808: -1.3,
            0.0968: -1.2, 0.1151: -1.1, 0.1357: -1.0, 0.1587: -0.9, 0.1841: -0.8,
            0.2119: -0.7, 0.2420: -0.6, 0.2743: -0.5, 0.3085: -0.4, 0.3446: -0.3,
            0.3821: -0.2, 0.4207: -0.1, 0.4602: 0.0, 0.5000: 0.0, 0.5398: 0.1,
            0.5793: 0.2, 0.6179: 0.3, 0.6554: 0.4, 0.6915: 0.5, 0.7257: 0.6,
            0.7580: 0.7, 0.7881: 0.8, 0.8159: 0.9, 0.8413: 1.0, 0.8643: 1.1,
            0.8849: 1.2, 0.9032: 1.3, 0.9192: 1.4, 0.9332: 1.5, 0.9452: 1.6,
            0.9554: 1.7, 0.9641: 1.8, 0.9713: 1.9, 0.9772: 2.0, 0.9821: 2.1,
            0.9861: 2.2, 0.9893: 2.3, 0.9918: 2.4, 0.9938: 2.5, 0.9953: 2.6,
            0.9965: 2.7, 0.9974: 2.8, 0.9981: 2.9, 0.9987: 3.0, 0.9990: 3.1,
            0.9993: 3.2, 0.9995: 3.3, 0.9996: 3.4, 0.9997: 3.5, 0.9998: 3.6,
            0.9999: 3.7, 1.0000: 3.9
        }
        return tabla
    
    def encontrar_z(self, probabilidad):
        """Encuentra el valor Z para una probabilidad dada (simulando tabla Z)"""
        # Encontrar el valor Z más cercano en la tabla
        prob_redondeada = round(probabilidad, 4)
        if prob_redondeada in self.tabla_z:
            return self.tabla_z[prob_redondeada]
        
        # Interpolación simple
        claves = sorted(self.tabla_z.keys())
        for i in range(len(claves)-1):
            if claves[i] <= probabilidad <= claves[i+1]:
                z1 = self.tabla_z[claves[i]]
                z2 = self.tabla_z[claves[i+1]]
                # Interpolación lineal
                return z1 + (z2 - z1) * (probabilidad - claves[i]) / (claves[i+1] - claves[i])
        
        return 0.0  # Valor por defecto
    
    def generar_llegada_cliente(self, tasa):
        """Genera tiempo entre llegadas exponencial usando transformada inversa"""
        # Según fórmula en fotos: t_a = -ln(1-U)/λ
        U = random.random()
        t = -math.log(1 - U) / tasa if U < 1 else 100  # Evitar log(0)
        return round(t, 2)
    
    def generar_retraso_autobus(self):
        """Genera retraso normal usando transformada inversa y tabla Z"""
        # Según fotos: U -> Z -> t_i = μ + (σ * z)
        U = random.random()
        Z = self.encontrar_z(U)
        retraso = self.media_retraso + (self.desviacion_retraso * Z)
        return max(0, round(retraso, 2))  # Retraso no negativo
    
    def simular_escenario(self, frecuencia_bus, duracion_minutos):
        """Realiza la simulación para un escenario específico"""
        # Inicialización (como en las fotos)
        tiempo_actual = 0.0
        num_clientes = 0
        tiempo_siguiente_cliente = self.generar_llegada_cliente(self.tasa_llegadas)
        
        # Programar primer autobús (con retraso)
        retraso = self.generar_retraso_autobus()
        tiempo_siguiente_bus = retraso  # Primer autobús llega con retraso
        
        # Variables para estadísticas
        tiempos_espera = []
        max_clientes = 0
        suma_clientes_tiempo = 0
        tiempo_anterior = 0.0
        area_bajo_curva = 0.0  # Para promedio de clientes
        eventos = []
        
        # Lista de llegadas programadas de autobuses (cada 'frecuencia' minutos)
        siguiente_bus_programado = frecuencia_bus
        
        # Para calcular tiempos de espera individuales
        llegadas_clientes = []
        
        while tiempo_actual < duracion_minutos:
            # Determinar siguiente evento
            siguiente_evento = min(tiempo_siguiente_cliente, tiempo_siguiente_bus)
            
            # Actualizar área bajo curva para promedio de clientes
            delta_t = siguiente_evento - tiempo_anterior
            area_bajo_curva += num_clientes * delta_t
            tiempo_anterior = siguiente_evento
            
            # Actualizar máximo de clientes
            if num_clientes > max_clientes:
                max_clientes = num_clientes
            
            # Avanzar tiempo
            tiempo_actual = siguiente_evento
            
            # Registrar evento para tabla
            eventos.append({
                'Tiempo': tiempo_actual,
                'Evento': 'Cliente' if tiempo_actual == tiempo_siguiente_cliente else 'Autobús',
                'Clientes': num_clientes,
                'Siguiente Cliente': tiempo_siguiente_cliente,
                'Siguiente Autobús': tiempo_siguiente_bus
            })
            
            # Procesar evento
            if tiempo_actual == tiempo_siguiente_cliente:
                # Llega un cliente
                num_clientes += 1
                llegadas_clientes.append(tiempo_actual)  # Registrar hora de llegada
                
                # Programar siguiente cliente
                tiempo_siguiente_cliente = tiempo_actual + self.generar_llegada_cliente(self.tasa_llegadas)
                
            elif tiempo_actual == tiempo_siguiente_bus:
                # Llega un autobús
                if num_clientes > 0:
                    # Calcular tiempos de espera para los clientes que suben
                    for llegada in llegadas_clientes:
                        espera = tiempo_actual - llegada
                        tiempos_espera.append(espera)
                    
                    # Todos los clientes suben al autobús
                    num_clientes = 0
                    llegadas_clientes.clear()
                
                # Programar siguiente autobús
                siguiente_bus_programado += frecuencia_bus
                retraso = self.generar_retraso_autobus()
                tiempo_siguiente_bus = siguiente_bus_programado + retraso
        
        # Calcular estadísticas finales
        tiempo_promedio_espera = np.mean(tiempos_espera) if tiempos_espera else 0
        promedio_clientes = area_bajo_curva / duracion_minutos
        
        return {
            'tiempo_promedio_espera': round(tiempo_promedio_espera, 2),
            'promedio_clientes': round(promedio_clientes, 2),
            'max_clientes': max_clientes,
            'eventos': eventos,
            'tiempos_espera': tiempos_espera,
            'total_clientes_atendidos': len(tiempos_espera)
        }
    
    def iniciar_simulacion(self):
        """Inicia la simulación en un hilo separado"""
        if self.simulando:
            return
        
        try:
            duracion = int(self.duracion_sim.get())
            replicas = int(self.num_replicas.get())
            
            if duracion <= 0 or replicas <= 0:
                messagebox.showerror("Error", "Ingrese valores positivos")
                return
            
            self.btn_simular.config(state=tk.DISABLED)
            self.btn_detener.config(state=tk.NORMAL)
            self.simulando = True
            self.progreso['maximum'] = replicas * 2
            
            # Ejecutar en hilo separado
            thread = threading.Thread(target=self.ejecutar_simulaciones, args=(duracion, replicas))
            thread.daemon = True
            thread.start()
            
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores numéricos válidos")
    
    def ejecutar_simulaciones(self, duracion, replicas):
        """Ejecuta múltiples réplicas de simulación"""
        resultados_actual = []
        resultados_propuesto = []
        
        for i in range(replicas):
            # Simular escenario actual (20 minutos)
            resultado = self.simular_escenario(self.frecuencia_actual, duracion)
            resultados_actual.append(resultado)
            
            self.progreso['value'] = i + 1
            self.root.update_idletasks()
        
        for i in range(replicas):
            # Simular escenario propuesto (15 minutos)
            resultado = self.simular_escenario(self.frecuencia_propuesta, duracion)
            resultados_propuesto.append(resultado)
            
            self.progreso['value'] = replicas + i + 1
            self.root.update_idletasks()
        
        # Calcular promedios de réplicas
        self.resultados_actual = self.calcular_promedios(resultados_actual)
        self.resultados_propuesto = self.calcular_promedios(resultados_propuesto)
        
        # Guardar datos de la última réplica para mostrar
        self.datos_simulacion_actual = resultados_actual[-1]['eventos'] if resultados_actual else []
        self.datos_simulacion_propuesto = resultados_propuesto[-1]['eventos'] if resultados_propuesto else []
        
        # Actualizar interfaz
        self.root.after(0, self.mostrar_resultados_finales)
        
        self.simulando = False
        self.btn_simular.config(state=tk.NORMAL)
        self.btn_detener.config(state=tk.DISABLED)
        self.progreso['value'] = 0
    
    def calcular_promedios(self, resultados):
        """Calcula promedios de múltiples réplicas"""
        if not resultados:
            return {}
        
        promedios = {
            'tiempo_promedio_espera': np.mean([r['tiempo_promedio_espera'] for r in resultados]),
            'promedio_clientes': np.mean([r['promedio_clientes'] for r in resultados]),
            'max_clientes': np.mean([r['max_clientes'] for r in resultados]),
            'total_clientes_atendidos': np.mean([r['total_clientes_atendidos'] for r in resultados]),
            'replicas': len(resultados)
        }
        
        # Redondear valores
        for key in promedios:
            if isinstance(promedios[key], float):
                promedios[key] = round(promedios[key], 2)
        
        return promedios
    
    def mostrar_resultados_finales(self):
        """Muestra los resultados comparativos en la tabla"""
        # Limpiar tabla
        for item in self.tree_resultados.get_children():
            self.tree_resultados.delete(item)
        
        if not self.resultados_actual or not self.resultados_propuesto:
            return
        
        # Datos para la tabla comparativa
        datos = [
            ('Tiempo promedio de espera (min)', 
             self.resultados_actual['tiempo_promedio_espera'],
             self.resultados_propuesto['tiempo_promedio_espera']),
            
            ('Número promedio de clientes en cola',
             self.resultados_actual['promedio_clientes'],
             self.resultados_propuesto['promedio_clientes']),
            
            ('Número máximo de clientes en cola',
             self.resultados_actual['max_clientes'],
             self.resultados_propuesto['max_clientes']),
            
            ('Clientes atendidos por hora',
             self.resultados_actual['total_clientes_atendidos'] / (int(self.duracion_sim.get()) / 60),
             self.resultados_propuesto['total_clientes_atendidos'] / (int(self.duracion_sim.get()) / 60)),
            
            ('Tasa de servicio (clientes/min)',
             self.resultados_actual['total_clientes_atendidos'] / int(self.duracion_sim.get()),
             self.resultados_propuesto['total_clientes_atendidos'] / int(self.duracion_sim.get()))
        ]
        
        # Insertar datos en tabla
        for metrica, actual, propuesto in datos:
            mejora = 0
            if actual > 0:
                mejora = ((actual - propuesto) / actual) * 100 if metrica not in [
                    'Clientes atendidos por hora', 'Tasa de servicio (clientes/min)'] else \
                    ((propuesto - actual) / actual) * 100
            
            self.tree_resultados.insert('', 'end', values=(
                metrica,
                f"{actual:.2f}",
                f"{propuesto:.2f}",
                f"{mejora:+.1f}%"
            ))
        
        # Actualizar conclusiones
        self.actualizar_conclusiones()
        
        # Mostrar tabla de simulación
        self.mostrar_tabla_simulacion()
        
        # Actualizar gráficos
        self.mostrar_graficos()
    
    def actualizar_conclusiones(self):
        """Actualiza el texto de conclusiones"""
        texto = "CONCLUSIONES:\n\n"
        
        if self.resultados_actual and self.resultados_propuesto:
            tiempo_actual = self.resultados_actual['tiempo_promedio_espera']
            tiempo_propuesto = self.resultados_propuesto['tiempo_promedio_espera']
            mejora_tiempo = ((tiempo_actual - tiempo_propuesto) / tiempo_actual) * 100
            
            clientes_actual = self.resultados_actual['promedio_clientes']
            clientes_propuesto = self.resultados_propuesto['promedio_clientes']
            mejora_clientes = ((clientes_actual - clientes_propuesto) / clientes_actual) * 100
            
            max_actual = self.resultados_actual['max_clientes']
            max_propuesto = self.resultados_propuesto['max_clientes']
            mejora_max = ((max_actual - max_propuesto) / max_actual) * 100
            
            texto += f"1. El tiempo promedio de espera disminuye de {tiempo_actual} min a {tiempo_propuesto} min "
            texto += f"({mejora_tiempo:+.1f}% de mejora).\n\n"
            
            texto += f"2. El número promedio de clientes en cola disminuye de {clientes_actual:.2f} a {clientes_propuesto:.2f} "
            texto += f"({mejora_clientes:+.1f}% de mejora).\n\n"
            
            texto += f"3. El número máximo de clientes en cola disminuye de {max_actual:.1f} a {max_propuesto:.1f} "
            texto += f"({mejora_max:+.1f}% de mejora).\n\n"
            
            texto += "RECOMENDACIÓN: "
            if mejora_tiempo > 20 and mejora_clientes > 20:
                texto += "Se recomienda FUERTEMENTE implementar la nueva frecuencia de 15 minutos."
            elif mejora_tiempo > 10:
                texto += "Se recomienda implementar la nueva frecuencia de 15 minutos."
            else:
                texto += "La mejora es marginal. Considerar otros factores antes de implementar."
        
        self.texto_conclusiones.delete(1.0, tk.END)
        self.texto_conclusiones.insert(1.0, texto)
    
    def mostrar_tabla_simulacion(self):
        """Muestra la tabla de simulación detallada (como en las fotos)"""
        # Limpiar pestaña de datos
        for widget in self.tab_datos.winfo_children():
            widget.destroy()
        
        # Notebook interno para ambas tablas
        notebook_interno = ttk.Notebook(self.tab_datos)
        notebook_interno.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tabla para escenario actual
        frame_actual = ttk.Frame(notebook_interno)
        notebook_interno.add(frame_actual, text=f"Actual (20 min) - Última réplica")
        
        self.crear_tabla_detallada(frame_actual, self.datos_simulacion_actual)
        
        # Tabla para escenario propuesto
        frame_propuesto = ttk.Frame(notebook_interno)
        notebook_interno.add(frame_propuesto, text=f"Propuesto (15 min) - Última réplica")
        
        self.crear_tabla_detallada(frame_propuesto, self.datos_simulacion_propuesto)
    
    def crear_tabla_detallada(self, parent, datos):
        """Crea una tabla detallada de simulación"""
        if not datos:
            label = ttk.Label(parent, text="No hay datos de simulación")
            label.pack(pady=50)
            return
        
        # Frame con scrollbars
        frame_scroll = ttk.Frame(parent)
        frame_scroll.pack(fill=tk.BOTH, expand=True)
        
        # Treeview para mostrar tabla
        columns = ('Tiempo', 'Evento', 'Clientes', 'Siguiente Cliente', 'Siguiente Autobús')
        tree = ttk.Treeview(frame_scroll, columns=columns, show='headings', height=20)
        
        # Definir columnas
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150 if col == 'Tiempo' else 100)
        
        # Scrollbars
        vsb = ttk.Scrollbar(frame_scroll, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame_scroll, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Empaquetar
        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        hsb.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Configurar expansión
        frame_scroll.columnconfigure(0, weight=1)
        frame_scroll.rowconfigure(0, weight=1)
        
        # Insertar datos
        for evento in datos[:100]:  # Limitar a 100 filas para rendimiento
            tree.insert('', 'end', values=(
                f"{evento['Tiempo']:.2f}",
                evento['Evento'],
                evento['Clientes'],
                f"{evento['Siguiente Cliente']:.2f}",
                f"{evento['Siguiente Autobús']:.2f}"
            ))
    
    def mostrar_graficos(self):
        """Muestra gráficos comparativos"""
        # Limpiar pestaña de gráficos
        for widget in self.tab_graficos.winfo_children():
            widget.destroy()
        
        if not self.resultados_actual or not self.resultados_propuesto:
            return
        
        # Crear figura
        fig = Figure(figsize=(12, 8), dpi=100)
        
        # Gráfico 1: Comparación de métricas principales
        ax1 = fig.add_subplot(221)
        metricas = ['Tiempo Espera\n(min)', 'Clientes\nPromedio', 'Máximo\nClientes']
        valores_actual = [
            self.resultados_actual['tiempo_promedio_espera'],
            self.resultados_actual['promedio_clientes'],
            self.resultados_actual['max_clientes']
        ]
        valores_propuesto = [
            self.resultados_propuesto['tiempo_promedio_espera'],
            self.resultados_propuesto['promedio_clientes'],
            self.resultados_propuesto['max_clientes']
        ]
        
        x = np.arange(len(metricas))
        width = 0.35
        
        ax1.bar(x - width/2, valores_actual, width, label='Actual (20 min)', color='lightcoral')
        ax1.bar(x + width/2, valores_propuesto, width, label='Propuesto (15 min)', color='lightgreen')
        
        ax1.set_xlabel('Métricas')
        ax1.set_ylabel('Valor')
        ax1.set_title('Comparación de Métricas Principales')
        ax1.set_xticks(x)
        ax1.set_xticklabels(metricas)
        ax1.legend()
        
        # Gráfico 2: Mejora porcentual
        ax2 = fig.add_subplot(222)
        mejoras = [
            ((self.resultados_actual['tiempo_promedio_espera'] - self.resultados_propuesto['tiempo_promedio_espera']) / 
             self.resultados_actual['tiempo_promedio_espera']) * 100,
            ((self.resultados_actual['promedio_clientes'] - self.resultados_propuesto['promedio_clientes']) / 
             self.resultados_actual['promedio_clientes']) * 100,
            ((self.resultados_actual['max_clientes'] - self.resultados_propuesto['max_clientes']) / 
             self.resultados_actual['max_clientes']) * 100
        ]
        
        colors = ['green' if m > 0 else 'red' for m in mejoras]
        bars = ax2.bar(metricas, mejoras, color=colors)
        ax2.set_ylabel('Mejora (%)')
        ax2.set_title('Mejora Porcentual con Nueva Frecuencia')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        
        # Añadir valores en las barras
        for bar, mejora in zip(bars, mejoras):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + (1 if height >= 0 else -3),
                    f'{mejora:+.1f}%', ha='center', va='bottom' if height >= 0 else 'top')
        
        # Gráfico 3: Evolución de clientes en el tiempo (ejemplo)
        ax3 = fig.add_subplot(212)
        
        # Simular datos de evolución (usando última réplica)
        if self.datos_simulacion_actual and self.datos_simulacion_propuesto:
            # Tomar primeros 10 eventos para claridad
            tiempos_actual = [e['Tiempo'] for e in self.datos_simulacion_actual[:10]]
            clientes_actual = [e['Clientes'] for e in self.datos_simulacion_actual[:10]]
            
            tiempos_propuesto = [e['Tiempo'] for e in self.datos_simulacion_propuesto[:10]]
            clientes_propuesto = [e['Clientes'] for e in self.datos_simulacion_propuesto[:10]]
            
            ax3.step(tiempos_actual, clientes_actual, where='post', label='Actual (20 min)', color='lightcoral', linewidth=2)
            ax3.step(tiempos_propuesto, clientes_propuesto, where='post', label='Propuesto (15 min)', color='lightgreen', linewidth=2)
            
            ax3.set_xlabel('Tiempo (minutos)')
            ax3.set_ylabel('Número de Clientes')
            ax3.set_title('Evolución de Clientes en la Parada (primeros eventos)')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
        
        fig.tight_layout()
        
        # Integrar con Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.tab_graficos)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Botón para guardar gráfico
        btn_frame = ttk.Frame(self.tab_graficos)
        btn_frame.pack(pady=5)
        
        ttk.Button(btn_frame, text="Guardar Gráficos como PNG",
                  command=lambda: fig.savefig('graficos_simulacion.png', dpi=300, bbox_inches='tight')).pack(side=tk.LEFT, padx=5)
    
    def detener_simulacion(self):
        """Detiene la simulación"""
        self.simulando = False
    
    def exportar_resultados(self):
        """Exporta resultados a Excel"""
        if not self.resultados_actual or not self.resultados_propuesto:
            messagebox.showwarning("Advertencia", "Primero ejecute la simulación")
            return
        
        try:
            # Crear DataFrames
            df_comparativo = pd.DataFrame({
                'Métrica': [
                    'Tiempo promedio de espera (min)',
                    'Número promedio de clientes en cola',
                    'Número máximo de clientes en cola',
                    'Clientes atendidos por hora',
                    'Tasa de servicio (clientes/min)'
                ],
                'Actual_20min': [
                    self.resultados_actual['tiempo_promedio_espera'],
                    self.resultados_actual['promedio_clientes'],
                    self.resultados_actual['max_clientes'],
                    self.resultados_actual['total_clientes_atendidos'] / (int(self.duracion_sim.get()) / 60),
                    self.resultados_actual['total_clientes_atendidos'] / int(self.duracion_sim.get())
                ],
                'Propuesto_15min': [
                    self.resultados_propuesto['tiempo_promedio_espera'],
                    self.resultados_propuesto['promedio_clientes'],
                    self.resultados_propuesto['max_clientes'],
                    self.resultados_propuesto['total_clientes_atendidos'] / (int(self.duracion_sim.get()) / 60),
                    self.resultados_propuesto['total_clientes_atendidos'] / int(self.duracion_sim.get())
                ]
            })
            
            # Exportar a Excel
            with pd.ExcelWriter('resultados_rta_simulacion.xlsx') as writer:
                df_comparativo.to_excel(writer, sheet_name='Comparativa', index=False)
                
                # Exportar tabla de simulación detallada
                if self.datos_simulacion_actual:
                    df_sim_actual = pd.DataFrame(self.datos_simulacion_actual)
                    df_sim_actual.to_excel(writer, sheet_name='Sim_Actual', index=False)
                
                if self.datos_simulacion_propuesto:
                    df_sim_propuesto = pd.DataFrame(self.datos_simulacion_propuesto)
                    df_sim_propuesto.to_excel(writer, sheet_name='Sim_Propuesto', index=False)
            
            messagebox.showinfo("Éxito", "Resultados exportados a 'resultados_rta_simulacion.xlsx'")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")
    
    def setup_ui(self):
        """Configura la interfaz gráfica (igual que antes, solo cambia el contenido)"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar expansión
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Título
        titulo = ttk.Label(main_frame, 
                          text="RTA - Simulación de Parada de Autobuses (7-9 AM)", 
                          font=('Arial', 18, 'bold'))
        titulo.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Frame de parámetros
        frame_parametros = ttk.LabelFrame(main_frame, text="Parámetros de Simulación", padding="15")
        frame_parametros.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Parámetros fijos
        ttk.Label(frame_parametros, text="Parámetros Fijos del Sistema:", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 10))
        
        # Fila 1
        ttk.Label(frame_parametros, text="Llegadas de clientes:").grid(row=1, column=0, padx=5, sticky=tk.W)
        ttk.Label(frame_parametros, text="Exponencial λ=0.5/min (30/hora)").grid(row=1, column=1, padx=5, sticky=tk.W)
        
        ttk.Label(frame_parametros, text="Retraso autobuses:").grid(row=1, column=2, padx=5, sticky=tk.W)
        ttk.Label(frame_parametros, text="Normal(μ=4min, σ=1min)").grid(row=1, column=3, padx=5, sticky=tk.W)
        
        # Fila 2
        ttk.Label(frame_parametros, text="Frecuencia Actual:").grid(row=2, column=0, padx=5, sticky=tk.W)
        ttk.Label(frame_parametros, text="20 minutos", font=('Arial', 9, 'bold')).grid(row=2, column=1, padx=5, sticky=tk.W)
        
        ttk.Label(frame_parametros, text="Frecuencia Propuesta:").grid(row=2, column=2, padx=5, sticky=tk.W)
        ttk.Label(frame_parametros, text="15 minutos", font=('Arial', 9, 'bold')).grid(row=2, column=3, padx=5, sticky=tk.W)
        
        # Parámetros de simulación
        ttk.Label(frame_parametros, text="Parámetros de Simulación:", 
                 font=('Arial', 10, 'bold')).grid(row=3, column=0, columnspan=4, sticky=tk.W, pady=(10, 5))
        
        ttk.Label(frame_parametros, text="Duración simulación:").grid(row=4, column=0, padx=5, sticky=tk.W)
        self.duracion_sim = ttk.Entry(frame_parametros, width=15)
        self.duracion_sim.grid(row=4, column=1, padx=5, sticky=tk.W)
        self.duracion_sim.insert(0, "120")  # 2 horas = 120 minutos
        ttk.Label(frame_parametros, text="minutos (7-9 AM)").grid(row=4, column=2, padx=5, sticky=tk.W)
        
        ttk.Label(frame_parametros, text="Número de réplicas:").grid(row=4, column=3, padx=5, sticky=tk.W)
        self.num_replicas = ttk.Entry(frame_parametros, width=10)
        self.num_replicas.grid(row=4, column=4, padx=5, sticky=tk.W)
        self.num_replicas.insert(0, "10")
        
        # Botones de control
        frame_botones = ttk.Frame(main_frame)
        frame_botones.grid(row=2, column=0, columnspan=2, pady=(0, 15))
        
        self.btn_simular = ttk.Button(frame_botones, text="▶ Iniciar Simulación", 
                                     command=self.iniciar_simulacion, width=20)
        self.btn_simular.pack(side=tk.LEFT, padx=5)
        
        self.btn_detener = ttk.Button(frame_botones, text="⏹ Detener Simulación", 
                                     command=self.detener_simulacion, state=tk.DISABLED, width=20)
        self.btn_detener.pack(side=tk.LEFT, padx=5)
        
        self.btn_exportar = ttk.Button(frame_botones, text="📊 Exportar Resultados", 
                                      command=self.exportar_resultados, width=20)
        self.btn_exportar.pack(side=tk.LEFT, padx=5)
        
        # Barra de progreso
        self.progreso = ttk.Progressbar(main_frame, length=400, mode='determinate')
        self.progreso.grid(row=3, column=0, columnspan=2, pady=(0, 10))
        ttk.Label(main_frame, text="Progreso de simulación:").grid(row=3, column=0, columnspan=2, pady=(0, 30), sticky=tk.W)
        
        # Frame para resultados
        frame_resultados = ttk.Frame(main_frame)
        frame_resultados.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar expansión del frame de resultados
        main_frame.rowconfigure(4, weight=1)
        
        # Notebook para pestañas
        self.notebook = ttk.Notebook(frame_resultados)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Pestañas
        self.tab_comparativa = ttk.Frame(self.notebook)
        self.tab_graficos = ttk.Frame(self.notebook)
        self.tab_datos = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_comparativa, text="📋 Resultados Comparativos")
        self.notebook.add(self.tab_graficos, text="📈 Gráficos")
        self.notebook.add(self.tab_datos, text="📊 Tabla de Simulación")
        
        self.setup_tab_comparativa()
    
    def setup_tab_comparativa(self):
        """Configura la pestaña de resultados comparativos"""
        # Frame para tabla comparativa
        frame_tabla = ttk.Frame(self.tab_comparativa)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Crear Treeview para resultados
        columns = ('Metrica', 'Actual_20min', 'Propuesto_15min', 'Mejora')
        self.tree_resultados = ttk.Treeview(frame_tabla, columns=columns, show='headings', height=8)
        
        # Definir columnas
        self.tree_resultados.heading('Metrica', text='Métrica')
        self.tree_resultados.heading('Actual_20min', text='Actual (20 min)')
        self.tree_resultados.heading('Propuesto_15min', text='Propuesto (15 min)')
        self.tree_resultados.heading('Mejora', text='Mejora %')
        
        self.tree_resultados.column('Metrica', width=250)
        self.tree_resultados.column('Actual_20min', width=150)
        self.tree_resultados.column('Propuesto_15min', width=150)
        self.tree_resultados.column('Mejora', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tree_resultados.yview)
        self.tree_resultados.configure(yscrollcommand=scrollbar.set)
        
        self.tree_resultados.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Frame para conclusiones
        frame_conclusiones = ttk.LabelFrame(self.tab_comparativa, text="📝 Conclusiones y Recomendaciones", padding="10")
        frame_conclusiones.pack(fill=tk.X, padx=10, pady=10)
        
        self.texto_conclusiones = tk.Text(frame_conclusiones, height=8, wrap=tk.WORD, font=('Arial', 10))
        scrollbar_texto = ttk.Scrollbar(frame_conclusiones, orient=tk.VERTICAL, command=self.texto_conclusiones.yview)
        self.texto_conclusiones.configure(yscrollcommand=scrollbar_texto.set)
        
        self.texto_conclusiones.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_texto.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Texto inicial en conclusiones
        texto_inicial = "EJECUTE LA SIMULACIÓN para ver resultados y recomendaciones.\n\n"
        texto_inicial += "La simulación comparará:\n"
        texto_inicial += "1. Tiempo promedio de espera de clientes\n"
        texto_inicial += "2. Número promedio de clientes en la parada\n"
        texto_inicial += "3. Número máximo de clientes en la parada\n"
        texto_inicial += "4. Efectividad del cambio de frecuencia (20min → 15min)"
        
        self.texto_conclusiones.insert(1.0, texto_inicial)

def main():
    root = tk.Tk()
    app = SimulacionColasAutobuses(root)
    root.mainloop()

if __name__ == "__main__":
    main()