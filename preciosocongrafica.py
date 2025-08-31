import requests
import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import matplotlib
matplotlib.use("Agg")  # Evita conflictos con Tkinter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Configuración de apariencia
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class PimaApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PIMA Precios Agropecuarios")
        self.geometry("1200x700")
        self.resizable(True, True)

        # ---- Pantalla completa ----
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.exit_fullscreen)
        self.is_fullscreen = False

        # Encabezado
        self.label_title = ctk.CTkLabel(
            self,
            text="Precios PIMA",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="center"
        )
        self.label_title.pack(pady=20)

        # Barra de búsqueda
        self.search_frame = ctk.CTkFrame(self)
        self.search_frame.pack(pady=10, fill="x", padx=20)

        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Buscar producto, unidad o fecha...")
        self.search_entry.pack(side="left", padx=10, pady=10, fill="x", expand=True)
        
        self.search_button = ctk.CTkButton(self.search_frame, text="Buscar", command=self.buscar_producto)
        self.search_button.pack(side="left", padx=10)

        self.refresh_button = ctk.CTkButton(
            self.search_frame,
            text="Actualizar Datos",
            command=self.cargar_datos,
            fg_color="orange",
            hover_color="darkorange"
        )
        self.refresh_button.pack(side="left", padx=10)

        # Marco principal dividido (tabla + gráfica)
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # ---- Tabla de productos ----
        self.tree_frame = ctk.CTkFrame(self.main_frame)
        self.tree_frame.pack(side="left", fill="both", expand=True, padx=10)

        self.columns = ("Producto", "Unidad", "Mayorista", "Mínimo", "Máximo", "Moda", "Promedio", "Fecha")
        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings")

        col_widths = {
            "Producto": 200,
            "Unidad": 80,
            "Mayorista": 100,
            "Mínimo": 80,
            "Máximo": 80,
            "Moda": 80,
            "Promedio": 100,
            "Fecha": 120
        }
        for col in self.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 100), anchor="center")

        # Scrollbars
        self.scroll_y = ctk.CTkScrollbar(self.tree_frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll_y.set)
        self.scroll_y.pack(side="right", fill="y")

        self.scroll_x = ctk.CTkScrollbar(self.tree_frame, orientation="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=self.scroll_x.set)
        self.scroll_x.pack(side="bottom", fill="x")

        self.tree.pack(fill="both", expand=True)

        # Evento: seleccionar producto
        self.tree.bind("<<TreeviewSelect>>", self.mostrar_grafica_producto)

        # ---- Área de gráfica ----
        self.graph_frame = ctk.CTkFrame(self.main_frame)
        self.graph_frame.pack(side="right", fill="both", expand=True, padx=10)

        self.canvas = None  # Aquí guardamos la gráfica embebida

        # Inicializar datos
        self.datos = []
        self.cargar_datos()

    # ---------- Funciones de pantalla completa ----------
    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)

    def exit_fullscreen(self, event=None):
        self.is_fullscreen = False
        self.attributes("-fullscreen", False)

    # ---------- Datos ----------
    def cargar_datos(self):
        try:
            response = requests.get(
                "https://raw.githubusercontent.com/yeifer125/iadatos/main/historial.json",
                timeout=10
            )
            response.raise_for_status()
            self.datos = response.json()
            self.mostrar_datos(self.datos)
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Error", f"No se pudo obtener datos:\n{e}")
        except ValueError:
            messagebox.showerror("Error", "El formato de datos no es válido (JSON incorrecto).")

    def mostrar_datos(self, datos):
        for row in self.tree.get_children():
            self.tree.delete(row)

        def parse_fecha(fecha_str):
            formatos = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"]
            for fmt in formatos:
                try:
                    return datetime.strptime(fecha_str.strip(), fmt)
                except:
                    continue
            return None

        datos_convertidos = []
        for p in datos:
            fecha_dt = parse_fecha(p["fecha"])
            if fecha_dt:
                datos_convertidos.append((fecha_dt, p))

        datos_ordenados = sorted(datos_convertidos, key=lambda x: x[0], reverse=True)

        for _, producto in datos_ordenados:
            self.tree.insert("", "end", values=(
                producto["producto"],
                producto["unidad"],
                producto["mayorista"],
                producto["minimo"],
                producto["maximo"],
                producto["moda"],
                producto["promedio"],
                producto["fecha"]
            ))

    def buscar_producto(self):
        query = self.search_entry.get().lower()
        if query == "":
            self.mostrar_datos(self.datos)
        else:
            filtrados = [
                p for p in self.datos
                if query in p["producto"].lower()
                or query in p["unidad"].lower()
                or query in p["fecha"].lower()
            ]
            self.mostrar_datos(filtrados)

    # ---------- Gráfica ----------
    def mostrar_grafica_producto(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        
        item = self.tree.item(selected[0])
        producto_nombre = item["values"][0]

        datos_producto = [p for p in self.datos if p["producto"] == producto_nombre]

        def parse_fecha(fecha_str):
            formatos = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"]
            for fmt in formatos:
                try:
                    return datetime.strptime(fecha_str.strip(), fmt)
                except:
                    continue
            return None

        datos_ordenados = sorted(
            [(parse_fecha(p["fecha"]), p) for p in datos_producto if parse_fecha(p["fecha"])],
            key=lambda x: x[0]
        )

        if not datos_ordenados:
            return

        fechas = [d[0].strftime("%Y-%m-%d") for d in datos_ordenados]
        precios_moda = [float(d[1]["moda"]) for d in datos_ordenados]

        # Crear figura
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.bar(fechas, precios_moda, color="green")
        ax.set_title(f"precio moda - {producto_nombre}")
        ax.set_xlabel("Fecha")
        ax.set_ylabel("Precio (Moda)")
        plt.xticks(rotation=90, ha='center')  # 🔹 fechas en vertical
        plt.tight_layout()  # 🔹 evita que se corten las etiquetas

        # Limpiar gráfica previa
        if self.canvas:
            self.canvas.get_tk_widget().destroy()

        # Insertar gráfica en Tkinter
        self.canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Cerrar figura para evitar callbacks fantasma
        plt.close(fig)

if __name__ == "__main__":
    app = PimaApp()
    app.mainloop()
