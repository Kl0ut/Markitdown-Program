import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
from pathlib import Path
import threading
import shutil
import sys

class MarkitdownGUI:
    @staticmethod
    def find_markitdown():
        """Detecta la ubicación de markitdown en el sistema"""
        
        # Opción 1: Buscar en PATH (si está instalado globalmente con pip)
        markitdown_in_path = shutil.which("markitdown")
        if markitdown_in_path:
            return markitdown_in_path
        
        # Opción 2: Rutas comunes de instalación
        common_paths = [
            r"C:\Users\night\Markitdown\.venv\Scripts\markitdown",
            r"C:\Users\night\Markitdown\.venv\Scripts\markitdown.exe",
            os.path.expanduser(r"~\Markitdown\.venv\Scripts\markitdown"),
            os.path.expanduser(r"~\Markitdown\.venv\Scripts\markitdown.exe"),
            os.path.expanduser(r"~\AppData\Local\Programs\markitdown\markitdown.exe"),
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        # Opción 3: Buscar en todas las unidades (para diferentes PCs)
        try:
            for drive in "CDEFGHIJ":
                base_path = f"{drive}:\\Users"
                if os.path.exists(base_path):
                    for user_folder in os.listdir(base_path):
                        markitdown_exe = os.path.join(
                            base_path, user_folder, "Markitdown", ".venv", "Scripts", "markitdown.exe"
                        )
                        if os.path.exists(markitdown_exe):
                            return markitdown_exe
        except:
            pass
        
        return None

    def install_markitdown(self):
        """Instala markitdown en una carpeta seleccionada por el usuario"""
        # Mostrar diálogo para seleccionar carpeta de instalación
        install_dir = filedialog.askdirectory(
            title="Selecciona la carpeta donde instalar Markitdown",
            initialdir=os.path.expanduser("~")
        )

        if not install_dir:
            messagebox.showwarning("Instalación cancelada", "No se seleccionó una carpeta")
            return False

        # Crear ventana emergente con progreso
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Instalando Markitdown")
        progress_window.geometry("400x150")
        progress_window.resizable(False, False)

        # Etiqueta de estado
        status_label = ttk.Label(progress_window, text="Iniciando instalación...", wraplength=350)
        status_label.pack(pady=10)

        # Barra de progreso
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10, padx=20, fill=tk.X)
        progress_bar.start()

        # Botón para cancelar
        cancel_btn = ttk.Button(progress_window, text="Cancelar", command=progress_window.destroy)
        cancel_btn.pack(pady=5)

        def run_installation():
            try:
                # Actualizar estado
                status_label.config(text="Clonando repositorio...")
                progress_window.update()

                # Ruta de instalación completa
                markitdown_install_path = os.path.join(install_dir, "markitdown")

                # Clonar repositorio
                clone_command = f'git clone https://github.com/microsoft/markitdown.git "{markitdown_install_path}"'
                result = subprocess.run(clone_command, shell=True, capture_output=True, text=True)

                if result.returncode != 0:
                    raise Exception(f"Error al clonar repositorio: {result.stderr}")

                # Actualizar estado
                status_label.config(text="Instalando dependencias...")
                progress_window.update()

                # Instalar con pip en desarrollo (editable mode)
                install_command = f'{sys.executable} -m pip install -e "{markitdown_install_path}"'
                result = subprocess.run(install_command, shell=True, capture_output=True, text=True)

                if result.returncode != 0:
                    raise Exception(f"Error al instalar dependencias: {result.stderr}")

                # Éxito
                progress_bar.stop()
                status_label.config(text="✓ ¡Instalación completada!")
                cancel_btn.config(text="Cerrar")
                messagebox.showinfo(
                    "Instalación exitosa",
                    f"Markitdown ha sido instalado correctamente en:\n{markitdown_install_path}"
                )
                progress_window.destroy()
                return True

            except Exception as e:
                progress_bar.stop()
                status_label.config(text="Error en la instalación")
                cancel_btn.config(text="Cerrar")
                messagebox.showerror("Error de instalación", str(e))
                progress_window.destroy()
                return False

        # Ejecutar instalación en hilo separado
        thread = threading.Thread(target=run_installation, daemon=True)
        thread.start()

        return True

    def __init__(self, root):
        self.root = root
        self.root.title("Markitdown Converter")
        self.root.geometry("550x450")
        self.root.resizable(False, False)
        # Detectar ruta de markitdown
        self.markitdown_path = self.find_markitdown()

        if not self.markitdown_path:
            # Ofrecer opción de instalar
            result = messagebox.askyesno(
                "Markitdown no encontrado",
                "No se encontró markitdown instalado.\n\n"
                "¿Deseas instalarlo ahora?"
            )

            if result:
                if self.install_markitdown():
                    # Intentar encontrar markitdown nuevamente
                    self.markitdown_path = self.find_markitdown()
                    if not self.markitdown_path:
                        messagebox.showerror(
                            "Error",
                            "No se pudo completar la instalación o no se encontró markitdown."
                        )
                        self.root.destroy()
                        return
                else:
                    self.root.destroy()
                    return
            else:
                self.root.destroy()
                return        
        # Variable para almacenar el archivo seleccionado
        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        
        # Marco principal
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        title_label = ttk.Label(main_frame, text="Convertidor Markitdown", font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Sección de archivo de entrada
        input_label = ttk.Label(main_frame, text="Archivo de entrada:", font=("Arial", 10))
        input_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        # Botón para seleccionar archivo
        select_button = ttk.Button(main_frame, text="Seleccionar archivo", command=self.select_input_file)
        select_button.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Mostrar archivo seleccionado
        self.input_display = ttk.Label(main_frame, text="Ningún archivo seleccionado", 
                                     foreground="gray", wraplength=350)
        self.input_display.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Sección de archivo de salida
        output_label = ttk.Label(main_frame, text="Archivo Markdown de salida:", font=("Arial", 10))
        output_label.grid(row=4, column=0, sticky=tk.W, pady=(15, 5))
        
        # Botón para seleccionar ubicación de salida
        output_button = ttk.Button(main_frame, text="Elegir ubicación y nombre", command=self.select_output)
        output_button.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Mostrar archivo de salida
        self.output_display = ttk.Label(main_frame, text="No configurado", 
                                        foreground="gray", wraplength=350)
        self.output_display.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Botón para convertir
        self.convert_button = ttk.Button(main_frame, text="Convertir", command=self.convert)
        self.convert_button.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=20)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Etiqueta de estado
        self.status_label = ttk.Label(main_frame, text="Listo", foreground="blue")
        self.status_label.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
    
    def select_input_file(self):
        """Abre diálogo para seleccionar un archivo de entrada"""
        file_path = filedialog.askopenfilename(
            title="Selecciona un archivo",
            filetypes=[
                ("Documentos de texto", "*.txt *.md *.rtf *.csv"),
                ("Archivos PDF", "*.pdf"),
                ("Documentos de Word", "*.doc *.docx"),
                ("Hojas de cálculo", "*.xls *.xlsx"),
                ("Todos los archivos", "*.*"),
            ]
        )
        
        if file_path:
            self.input_file.set(file_path)
            # Mostrar solo el nombre del archivo
            file_name = os.path.basename(file_path)
            self.input_display.config(text=file_name, foreground="black")
    
    def select_output(self):
        """Abre diálogo para guardar archivo Markdown"""
        file_path = filedialog.asksaveasfilename(
            title="Guarda el archivo Markdown",
            defaultextension=".md",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")]
        )
        
        if file_path:
            self.output_file.set(file_path)
            # Mostrar solo el nombre del archivo
            file_name = os.path.basename(file_path)
            self.output_display.config(text=file_name, foreground="black")
    
    def convert(self):
        """Ejecuta la conversión con markitdown"""
        if not self.input_file.get():
            messagebox.showerror("Error", "Por favor selecciona un archivo de entrada")
            return
        
        if not self.output_file.get():
            messagebox.showerror("Error", "Por favor elige la ubicación de salida")
            return
        
        # Ejecutar en hilo separado para no congelar la GUI
        thread = threading.Thread(target=self._run_conversion)
        thread.start()
    
    def _run_conversion(self):
        """Ejecuta la conversión (en hilo separado)"""
        try:
            self.convert_button.config(state='disabled')
            self.progress.start()
            self.status_label.config(text="Convirtiendo...", foreground="blue")
            self.root.update()
            
            # Obtener rutas
            input_path = self.input_file.get()
            output_path = self.output_file.get()
            
            # Verificar que el archivo de entrada existe
            if not os.path.exists(input_path):
                raise FileNotFoundError(f"No se encontró el archivo: {input_path}")
            
            # Usar la ruta de markitdown detectada
            command = f'"{self.markitdown_path}" "{input_path}"'
            
            # Ejecutar markitdown
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=300
            )
            
            # Verificar si hubo error
            if result.returncode != 0:
                raise Exception(f"Error en markitdown: {result.stderr}")
            
            # Guardar el resultado en el archivo de salida
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result.stdout)
            
            self.progress.stop()
            self.convert_button.config(state='normal')
            self.status_label.config(text="✓ Conversión completada", foreground="green")
            messagebox.showinfo("Éxito", f"Archivo guardado en:\n{output_path}")
            
        except FileNotFoundError as e:
            self.progress.stop()
            self.convert_button.config(state='normal')
            self.status_label.config(text="Error", foreground="red")
            messagebox.showerror("Error", str(e))
        
        except subprocess.TimeoutExpired:
            self.progress.stop()
            self.convert_button.config(state='normal')
            self.status_label.config(text="Error", foreground="red")
            messagebox.showerror("Error", "La conversión tardó demasiado tiempo")
        
        except Exception as e:
            self.progress.stop()
            self.convert_button.config(state='normal')
            self.status_label.config(text="Error", foreground="red")
            messagebox.showerror("Error", f"Ocurrió un error:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MarkitdownGUI(root)
    root.mainloop()
