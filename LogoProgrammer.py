import tkinter as tk
import time
import os
import sys
from PIL import Image, ImageTk, ImageDraw, ImageFont

# --- FUNCIÓN PARA GESTIONAR RUTAS DE RECURSOS EN EJECUTABLES ---
# Esta función es CRÍTICA para que PyInstaller encuentre los archivos PNG y la fuente en el .exe/.app
def resource_path(relative_path):
    """Obtiene la ruta absoluta a un recurso, funciona para desarrollo y para PyInstaller."""
    try:
        # Ruta base cuando la aplicación está empaquetada (PyInstaller)
        base_path = sys._MEIPASS
    except Exception:
        # Ruta base cuando la aplicación se ejecuta en modo script normal
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

# --- CONFIGURACIÓN PRINCIPAL ---
# 1. Definición de Escenas para Rotación
# Ahora usamos solo los nombres de archivo. PyInstaller se encargará de colocarlos correctamente.
SCENES = [
    {
        "id": "LOGO_INFO",
        "logo_path": r"C:\Users\Rick\logo_1.png",
        "ad_text": "¡Conoce mas en www.medssofia.com/!",
        "image_on_left": True, # Logo a la izquierda, Texto a la derecha
        "font_path": "arial.ttf", 
        "font_size": 42,         
        "text_color": "white",
        "bg_color": (252, 75, 8, 200) # Fondo negro (RGB: 0,0,0) con 70% de opacidad (Alpha: 180)
    },
    {
        "id": "CONTACTO",
        "logo_path": r"C:\Users\Rick\contacto.png", # ASUME QUE EXISTE contacts.png
        "ad_text": "Email: ventas@medssofia.com| Llama a:", 
        "image_on_left": False, # Texto a la izquierda, Logo a la derecha (POSICIÓN INVERTIDA)
        "font_path": "arial.ttf", 
        "font_size": 42,         
        "text_color": "white",
        "bg_color": (0, 50, 100, 200) # Fondo azul oscuro con 78% de opacidad (personalizable)
    }
]

# 2. Tiempos y Posicionamiento GENERALES
DISPLAY_SECONDS = 7             
ANIMATION_DURATION_SECONDS = 1  
SLIDE_STEPS = 50                
INTERVAL_MINUTES = 10           

BOTTOM_MARGIN = 50              
TEXT_SPACING = 20               
TEXT_VERTICAL_PADDING = 10      
# --- FIN DE CONFIGURACIÓN ---

class LogoApp:
    def __init__(self, master):
        self.master = master
        self.master.withdraw()
        self.logo_window = None
        self.photo_image = None
        self.running = True
        self.current_scene_index = 0
        
        self.screen_w = self.master.winfo_screenwidth()
        self.screen_h = self.master.winfo_screenheight()
        
        self.master.after(100, self.show_logo) 

    def show_logo(self):
        if not self.running:
            return

        current_scene = SCENES[self.current_scene_index]
        
        # OBTENEMOS LA RUTA SEGURA PARA EL LOGO
        logo_path = resource_path(current_scene["logo_filename"])
        
        ad_text = current_scene["ad_text"]
        image_on_left = current_scene["image_on_left"]
        font_path = current_scene["font_path"]
        font_size = current_scene["font_size"]
        text_color = current_scene["text_color"]
        bg_color = current_scene["bg_color"]

        print(f"[{time.strftime('%H:%M:%S')}] Mostrando banner deslizable (Escena {self.current_scene_index + 1}: {current_scene['id']})...")

        self.logo_window = tk.Toplevel(self.master)
        self.logo_window.overrideredirect(True)
        self.logo_window.attributes('-topmost', True)
        self.logo_window.wm_attributes("-alpha", 1.0)
        
        try:
            logo_img = Image.open(logo_path)
            
            # --- 1. Renderizar el texto a una imagen ---
            try:
                # OBTENEMOS LA RUTA SEGURA PARA LA FUENTE
                font_full_path = resource_path(font_path)
                font = ImageFont.truetype(font_full_path, font_size)
            except IOError:
                # Esto es crucial si la fuente no está en la máquina de GitHub Actions o en el paquete
                print(f"Advertencia: No se encontró la fuente '{font_path}'. Usando la fuente por defecto.")
                font = ImageFont.load_default()

            temp_img = Image.new('RGB', (1, 1))
            draw_temp = ImageDraw.Draw(temp_img)
            bbox = draw_temp.textbbox((0, 0), ad_text, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
            
            final_text_img_h = text_h + TEXT_VERTICAL_PADDING * 2 
            
            text_img = Image.new('RGBA', (text_w, final_text_img_h), (0,0,0,0))
            draw = ImageDraw.Draw(text_img)
            draw.text((0, TEXT_VERTICAL_PADDING), ad_text, font=font, fill=text_color)
            
            # --- 2. Combinar Logo y Texto en una sola imagen ---
            banner_width = logo_img.width + TEXT_SPACING + text_w
            banner_height = max(logo_img.height, final_text_img_h)
            
            combined_banner_img = Image.new('RGBA', (banner_width, banner_height), bg_color)
            
            # Lógica de Posicionamiento
            if image_on_left:
                y_offset_logo = (banner_height - logo_img.height) // 2
                combined_banner_img.paste(logo_img, (0, y_offset_logo), logo_img)
                
                y_offset_text = (banner_height - final_text_img_h) // 2
                combined_banner_img.paste(text_img, (logo_img.width + TEXT_SPACING, y_offset_text), text_img)
            else:
                y_offset_text = (banner_height - final_text_img_h) // 2
                combined_banner_img.paste(text_img, (0, y_offset_text), text_img)
                
                y_offset_logo = (banner_height - logo_img.height) // 2
                combined_banner_img.paste(logo_img, (text_w + TEXT_SPACING, y_offset_logo), logo_img)

            self.photo_image = ImageTk.PhotoImage(combined_banner_img)
            
            # --- 3. CÁLCULO DE POSICIÓN DINÁMICA ---
            self.final_x = (self.screen_w // 2) - (banner_width // 2) 
            self.final_y = self.screen_h - banner_height - BOTTOM_MARGIN 

            self.start_x = self.screen_w 
            self.current_x = self.start_x
            
            self.logo_window.geometry(f"{banner_width}x{banner_height}+{self.start_x}+{self.final_y}") 
            
            self.label = tk.Label(self.logo_window, image=self.photo_image, bg='black')
            self.label.pack()
            
            # Iniciar animación
            self.animation_start_time = time.time()
            self.master.after(int(ANIMATION_DURATION_SECONDS * 1000 / SLIDE_STEPS), self.animate_slide)
            
        except FileNotFoundError as e:
            # Ahora el error mostrará la ruta interna, ayudando a depurar problemas de PyInstaller
            print(f"Error: No se encontró el archivo '{e.filename}'. Asegúrate de que fue incluido con --add-data.")
            self.hide_logo()
        except Exception as e:
            print(f"Ocurrió un error al cargar o procesar la imagen/texto de la escena {self.current_scene_index + 1}: {e}")
            self.hide_logo()

    def animate_slide(self):
        if not self.running or not self.logo_window or not self.logo_window.winfo_exists():
            return

        elapsed_time = time.time() - self.animation_start_time
        
        if elapsed_time < ANIMATION_DURATION_SECONDS:
            progress = elapsed_time / ANIMATION_DURATION_SECONDS
            self.current_x = int(self.start_x - (self.start_x - self.final_x) * progress)
            self.logo_window.geometry(f"+{self.current_x}+{self.final_y}")
            
            delay_ms = int(ANIMATION_DURATION_SECONDS * 1000 / SLIDE_STEPS)
            self.master.after(delay_ms, self.animate_slide)
        else:
            self.logo_window.geometry(f"+{self.final_x}+{self.final_y}")
            print(f"[{time.strftime('%H:%M:%S')}] Animación completada. Visible por {DISPLAY_SECONDS} segundos.")
            self.master.after(DISPLAY_SECONDS * 1000, self.hide_logo)

    def hide_logo(self):
        if self.logo_window and self.logo_window.winfo_exists():
            print(f"[{time.strftime('%H:%M:%S')}] Ocultando banner...")
            self.logo_window.destroy()
            self.logo_window = None
            self.photo_image = None
        
        if self.running:
            if self.current_scene_index < len(SCENES) - 1:
                self.current_scene_index += 1
                print(f"[{time.strftime('%H:%M:%S')}] Cambiando inmediatamente a la escena {self.current_scene_index + 1}.")
                self.master.after(100, self.show_logo) 
            else:
                self.current_scene_index = 0
                delay_ms = INTERVAL_MINUTES * 60 * 1000
                print(f"[{time.strftime('%H:%M:%S')}] Secuencia completada. Programando repetición en {INTERVAL_MINUTES} minutos.")
                self.master.after(delay_ms, self.show_logo)

    def stop(self):
        self.running = False
        if self.logo_window and self.logo_window.winfo_exists():
            self.logo_window.destroy()
        self.master.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = LogoApp(root)
    root.mainloop()