import requests
import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime

# Configuración de apariencia
ctk.set_appearance_mode("dark")  # "light", "dark", "system"
ctk.set_default_color_theme("green")  # "blue", "green", "dark-blue"

class PimaApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PIMA Precios Agropecuarios")
        self.geometry("1000x600")
        self.resizable(False, False)

        # Encabezado
        self.label_title = ctk.CTkLabel(
            self,
            text="Precios Agropecuarios PIMA",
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

        # Marco de la tabla
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.pack(pady=20, padx=20, fill="both", expand=True)

        self.columns = ("Producto", "Unidad", "Mayorista", "Mínimo", "Máximo", "Moda", "Promedio", "Fecha")
        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings")

        # Ajustar anchos de columnas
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

        # Inicializar datos
        self.datos = []
        self.cargar_datos()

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
        # Limpiar tabla
        for row in self.tree.get_children():
            self.tree.delete(row)

        def parse_fecha(fecha_str):
            """Intenta convertir la fecha en datetime con varios formatos comunes."""
            formatos = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"]
            for fmt in formatos:
                try:
                    return datetime.strptime(fecha_str.strip(), fmt)
                except:
                    continue
            return None  # si no se puede convertir

        # Convertir y ordenar por fecha descendente
        datos_convertidos = []
        for p in datos:
            fecha_dt = parse_fecha(p["fecha"])
            if fecha_dt:
                datos_convertidos.append((fecha_dt, p))

        # Ordenar de más reciente a más antigua
        datos_ordenados = sorted(datos_convertidos, key=lambda x: x[0], reverse=True)

        # Agregar datos ya ordenados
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

if __name__ == "__main__":
    app = PimaApp()
    app.mainloop()
