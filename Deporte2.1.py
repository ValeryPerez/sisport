import tkinter as tk
from tkinter import messagebox, ttk
import json
import os

# --- CONFIGURACIÓN DE NEGOCIO ---
# Basado en el problema planteado
DEPORTES_PERMITIDOS = {
    "FUTBOL": 11, "KICKINGBALL": 9, "VOLEIBOL": 6,
    "TENIS": 1, "BALONCESTO": 5, "NATACION": 1
}
GENEROS = ["MASCULINO", "FEMENINO"]

# Paleta de Colores Elegante (Midnight Navy & Sky Blue)
COLOR_FONDO = "#0f172a" 
COLOR_CARD = "#1e293b"  
COLOR_ACCENTO = "#38bdf8" 
COLOR_TEXTO = "#f8fafc"
COLOR_PELIGRO = "#ef4444"

# --- MODELO DE DATOS ---
class Estudiante:
    def __init__(self, nombres, apellidos, cedula, edad, deporte, genero, tiene_equipo=False, en_revision=False):
        self.nombres = nombres.upper()
        self.apellidos = apellidos.upper()
        self.cedula = str(cedula)
        self.edad = int(edad)
        self.deporte = deporte.upper()
        self.genero = genero.upper()
        self.tiene_equipo = tiene_equipo
        self.en_revision = en_revision

    def to_dict(self):
        return self.__dict__

class SistemaDeporte:
    def __init__(self):
        self.archivo = "datos_sisport.json"
        self.estudiantes = self.cargar_datos()

    def cargar_datos(self):
        if os.path.exists(self.archivo):
            try:
                with open(self.archivo, 'r') as f:
                    return [Estudiante(**d) for d in json.load(f)]
            except: return []
        return []

    def guardar_datos(self):
        with open(self.archivo, 'w') as f:
            json.dump([e.to_dict() for e in self.estudiantes], f, indent=4)

# --- INTERFAZ DE ALTA CALIDAD ---
class AppSISPORT(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SISPORT v6.0 - Elite Management System")
        self.geometry("950x850")
        self.configure(bg=COLOR_FONDO)
        self.sistema = SistemaDeporte()
        self.aplicar_estilos()
        self.mostrar_menu_principal()

    def aplicar_estilos(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Frames y Labels
        style.configure("TFrame", background=COLOR_FONDO)
        style.configure("Card.TFrame", background=COLOR_CARD, relief="flat")
        style.configure("Header.TLabel", font=("Segoe UI", 32, "bold"), foreground=COLOR_ACCENTO, background=COLOR_FONDO)
        style.configure("Sub.TLabel", font=("Segoe UI", 12), foreground="#94a3b8", background=COLOR_FONDO)
        style.configure("Selector.TLabel", font=("Segoe UI", 10, "bold"), foreground=COLOR_ACCENTO, background=COLOR_FONDO)
        
        # Botones Modernos
        style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"), padding=15, width=30)
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), background=COLOR_ACCENTO, foreground=COLOR_FONDO)
        style.map("Action.TButton", background=[('active', '#7dd3fc')])
        
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), background=COLOR_PELIGRO, foreground="white")
        style.map("Danger.TButton", background=[('active', '#f87171')])

    def limpiar_pantalla(self):
        for widget in self.winfo_children(): widget.destroy()

    def crear_cabecera(self, titulo, subtitulo):
        header = tk.Frame(self, bg=COLOR_FONDO)
        header.pack(fill="x", pady=(40, 10))
        ttk.Label(header, text=titulo, style="Header.TLabel").pack()
        ttk.Label(header, text=subtitulo, style="Sub.TLabel").pack()
        tk.Frame(self, bg=COLOR_ACCENTO, height=3).pack(fill="x", padx=150, pady=25)

    def mostrar_menu_principal(self):
        self.limpiar_pantalla()
        self.crear_cabecera("SISPORT ELITE", "Gestión Deportiva Universitaria de Alto Rendimiento")
        
        container = ttk.Frame(self)
        container.pack(expand=True)
        
        for txt, cmd in [("👤 REGISTRO DE ESTUDIANTES", self.interfaz_estudiante),
                         ("🏢 MÓDULO DE COORDINACIÓN", self.interfaz_coordinacion),
                         ("🏃 MÓDULO DE ENTRENADOR", self.interfaz_entrenador)]:
            ttk.Button(container, text=txt, command=cmd, style="Primary.TButton").pack(pady=15)
        
        # Botón Reset (Recuperado)
        ttk.Button(self, text="BORRAR TODO EL SISTEMA", command=self.resetear_total, style="Danger.TButton").pack(side="bottom", pady=50)

    # --- 1. MÓDULO ESTUDIANTE (Corrección puntos 1, 3, 4) ---
    def interfaz_estudiante(self):
        self.limpiar_pantalla()
        self.crear_cabecera("INSCRIPCIÓN", "Registro oficial en la base de datos deportiva")
        
        card = ttk.Frame(self, style="Card.TFrame", padding=35); card.pack(pady=10)
        campos = ["Nombres", "Apellidos", "Cédula", "Edad", "Deporte"]
        entries = {}

        for i, c in enumerate(campos):
            ttk.Label(card, text=f"{c.upper()}:", font=("Segoe UI", 10, "bold"), foreground="white", background=COLOR_CARD).grid(row=i, column=0, sticky="e", padx=15, pady=12)
            e = tk.Entry(card, width=40, bg=COLOR_FONDO, fg="white", insertbackground="white", font=("Segoe UI", 11), border=0)
            e.grid(row=i, column=1, padx=15, pady=12)
            tk.Frame(card, bg=COLOR_ACCENTO, height=1).grid(row=i, column=1, sticky="swe", padx=15)
            entries[c] = e
        
        ttk.Label(card, text="GÉNERO:", font=("Segoe UI", 10, "bold"), foreground="white", background=COLOR_CARD).grid(row=5, column=0, sticky="e", padx=15, pady=12)
        cb = ttk.Combobox(card, values=GENEROS, state="readonly", width=38); cb.grid(row=5, column=1, padx=15, pady=12)

        def registrar():
            data = {k: v.get().strip() for k, v in entries.items()}
            g = cb.get()

            # Validación 4: Campos vacíos
            if not all(data.values()) or not g:
                messagebox.showerror("Error de Registro", "Todos los campos son obligatorios.")
                return

            # Validación 1: Cédula repetida
            if any(est.cedula == data["Cédula"] for est in self.sistema.estudiantes):
                messagebox.showerror("Error de Cédula", f"La cédula {data['Cédula']} ya se encuentra registrada.")
                return

            # Validación 3: Deporte correcto
            dep_final = data["Deporte"].upper()
            if dep_final not in DEPORTES_PERMITIDOS:
                messagebox.showerror("Deporte No Válido", f"El deporte '{dep_final}' no está en la lista permitida.\nPermitidos: {', '.join(DEPORTES_PERMITIDOS.keys())}")
                return

            # Guardar
            nuevo = Estudiante(data["Nombres"], data["Apellidos"], data["Cédula"], data["Edad"], dep_final, g)
            self.sistema.estudiantes.append(nuevo)
            self.sistema.guardar_datos()
            messagebox.showinfo("Éxito", "Atleta registrado exitosamente.")
            self.mostrar_menu_principal()

        btn_f = ttk.Frame(self); btn_f.pack(pady=30)
        ttk.Button(btn_f, text="CONFIRMAR REGISTRO", command=registrar, style="Action.TButton").pack(side="left", padx=10)
        ttk.Button(btn_f, text="VOLVER", command=self.mostrar_menu_principal).pack(side="left")

    # --- 2. MÓDULO COORDINACIÓN 
    def interfaz_coordinacion(self):
        self.limpiar_pantalla()
        self.crear_cabecera("COORDINACIÓN", "Filtrado y procesamiento de atletas")

        filtros = ttk.Frame(self, padding=20); filtros.pack()
        
        # Selectores con subtítulos
        f1 = ttk.Frame(filtros); f1.pack(side="left", padx=20)
        ttk.Label(f1, text="DEPORTE", style="Selector.TLabel").pack(anchor="w")
        dep_cb = ttk.Combobox(f1, values=list(DEPORTES_PERMITIDOS.keys()), width=25); dep_cb.pack(pady=5)

        f2 = ttk.Frame(filtros); f2.pack(side="left", padx=20)
        ttk.Label(f2, text="GÉNERO", style="Selector.TLabel").pack(anchor="w")
        gen_cb = ttk.Combobox(f2, values=GENEROS, state="readonly", width=25); gen_cb.pack(pady=5)

        lb = tk.Listbox(self, width=100, height=15, bg=COLOR_CARD, fg="white", font=("Consolas", 11), border=0, selectmode=tk.MULTIPLE)
        lb.pack(pady=20, padx=50)

        est_cache = []
        def buscar():
            nonlocal est_cache; lb.delete(0, tk.END)
            d, g = dep_cb.get().upper(), gen_cb.get().upper()
            
            est_cache = [e for e in self.sistema.estudiantes if e.deporte == d and e.genero == g]
            
            # Validación 2: Si no hay estudiantes
            if not est_cache:
                messagebox.showwarning("Sin Resultados", f"No se encontraron estudiantes registrados en {d} ({g}).")
                return

            for e in est_cache:
                st = "[EQUIPO]" if e.tiene_equipo else ("[REV]" if e.en_revision else "[LIBRE]")
                lb.insert(tk.END, f" {e.cedula.ljust(12)} | {e.nombres} {e.apellidos} | STATUS: {st}")

        def enviar():
            idxs = lb.curselection()
            if not idxs:
                messagebox.showerror("Error", "Seleccione al menos un estudiante de la lista.")
                return
            for i in idxs:
                if est_cache[i].tiene_equipo:
                    messagebox.showerror("Acción Denegada", f"El atleta {est_cache[i].cedula} ya pertenece a un equipo.")
                    return
                est_cache[i].en_revision = True
            self.sistema.guardar_datos()
            messagebox.showinfo("Proceso Exitoso", "Prospectos enviados al entrenador.")
            buscar()

        f_btns = ttk.Frame(self); f_btns.pack()
        ttk.Button(f_btns, text="🔍 BUSCAR REGISTROS", command=buscar).pack(side="left", padx=10)
        ttk.Button(f_btns, text="🚀 ENVIAR A REVISIÓN", command=enviar, style="Action.TButton").pack(side="left", padx=10)
        ttk.Button(f_btns, text="VOLVER", command=self.mostrar_menu_principal).pack(side="left", padx=10)

    # --- 3. MÓDULO ENTRENADOR 
    def interfaz_entrenador(self):
        self.limpiar_pantalla()
        self.crear_cabecera("ENTRENADOR", "Evaluación técnica y formación de equipos")

        filtros = ttk.Frame(self, padding=20); filtros.pack()
        f1 = ttk.Frame(filtros); f1.pack(side="left", padx=20)
        ttk.Label(f1, text="DEPORTE A EVALUAR", style="Selector.TLabel").pack(anchor="w")
        d_cb = ttk.Combobox(f1, values=list(DEPORTES_PERMITIDOS.keys()), width=25); d_cb.pack(pady=5)

        f2 = ttk.Frame(filtros); f2.pack(side="left", padx=20)
        ttk.Label(f2, text="GÉNERO A EVALUAR", style="Selector.TLabel").pack(anchor="w")
        g_cb = ttk.Combobox(f2, values=GENEROS, state="readonly", width=25); g_cb.pack(pady=5)

        lb = tk.Listbox(self, width=90, height=12, bg=COLOR_CARD, fg="white", font=("Consolas", 11), border=0, selectmode=tk.MULTIPLE)
        lb.pack(pady=10)

        lbl_min = ttk.Label(self, text="Seleccione categoría para ver requerimientos", font=("Segoe UI", 10, "italic"), foreground="#fbbf24", background=COLOR_FONDO)
        lbl_min.pack(pady=5)

        current_list = []
        def cargar():
            nonlocal current_list; lb.delete(0, tk.END)
            d, g = d_cb.get().upper(), g_cb.get().upper()
            if not d or not g: return
            
            lbl_min.config(text=f"REQUERIMIENTO MÍNIMO PARA {d}: {DEPORTES_PERMITIDOS[d]} ATLETAS.")
            
            current_list = [e for e in self.sistema.estudiantes if e.deporte == d and e.genero == g and e.en_revision and not e.tiene_equipo]
            
            # Validación 5: Si no hay estudiantes en lista del entrenador
            if not current_list:
                messagebox.showwarning("Lista Vacía", "No hay estudiantes pendientes de revisión para esta categoría.")
                return

            for e in current_list: lb.insert(tk.END, f" {e.cedula.ljust(15)} | {e.nombres} {e.apellidos}")

        def formar():
            idxs = lb.curselection(); d = d_cb.get().upper()
            if not idxs: return
            if len(idxs) < DEPORTES_PERMITIDOS[d]:
                messagebox.showerror("Falta de Personal", f"El equipo de {d} requiere un mínimo de {DEPORTES_PERMITIDOS[d]} jugadores.\nSeleccionados: {len(idxs)}")
                return
            for i in idxs: current_list[i].tiene_equipo = True
            for e in current_list: e.en_revision = False
            self.sistema.guardar_datos()
            messagebox.showinfo("Éxito", "El equipo ha sido conformado oficialmente.")
            self.mostrar_menu_principal()

        def rechazar():
            # Basado en el requerimiento de "no aptos"
            if not current_list: return
            for e in current_list: e.en_revision = False
            self.sistema.guardar_datos()
            messagebox.showwarning("RECHAZO TÉCNICO", "No se tiene un equipo capacitado y no podrán practicar.")
            self.mostrar_menu_principal()

        f_b = ttk.Frame(self); f_b.pack(pady=15)
        ttk.Button(f_b, text="📥 CARGAR PENDIENTES", command=cargar).pack(side="left", padx=10)
        ttk.Button(f_b, text="✅ APROBAR EQUIPO", command=formar, style="Action.TButton").pack(side="left", padx=10)
        ttk.Button(f_b, text="❌ NINGUNO ES APTO", command=rechazar, style="Danger.TButton").pack(side="left", padx=10)
        ttk.Button(self, text="VOLVER AL MENÚ", command=self.mostrar_menu_principal).pack(pady=10)

    def resetear_total(self):
        if messagebox.askyesno("BORRADO TOTAL", "¿Está absolutamente seguro? Se eliminarán todos los archivos y datos."):
            self.sistema.estudiantes = []
            self.sistema.guardar_datos()
            messagebox.showinfo("Sistema", "Base de datos reseteada.")
            self.mostrar_menu_principal()

if __name__ == "__main__":
    app = AppSISPORT()
    app.mainloop()