"""
Мини-приложение для добавления текста на изображение.
Использует Pillow (PIL) для обработки изображений и tkinter для GUI.
"""

import tkinter as tk
from tkinter import filedialog, colorchooser, simpledialog
from PIL import Image, ImageDraw, ImageTk, ImageFont
import os


class ImageTextApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Добавить текст на изображение")
        self.root.geometry("1000x700")

        # Переменные
        self.original_image = None  # Оригинальное изображение (PIL)
        self.display_image = None  # Изображение для отображения (ImageTk)
        self.canvas_image = None   # Объект изображения на canvas
        self.text_color = "red"
        self.font_size = 24
        self.current_text = "Ваш текст"
        self.text_positions = []  # Список кортежей (x, y, text)

        # Настройка GUI
        self.setup_ui()

    def setup_ui(self):
        # Верхняя панель управления
        control_frame = tk.Frame(self.root, bg="#f0f0f0", height=60)
        control_frame.pack(fill="x", side="top")
        control_frame.pack_propagate(False)

        # Кнопка загрузки изображения
        btn_load = tk.Button(
            control_frame,
            text="📂 Загрузить изображение",
            command=self.load_image,
            font=("Arial", 11),
            bg="#4CAF50",
            fg="white",
            padx=15,
            pady=8
        )
        btn_load.pack(side="left", padx=10, pady=10)

        # Поле ввода текста
        tk.Label(control_frame, text="Текст:", bg="#f0f0f0", font=("Arial", 10)).pack(side="left", padx=(20, 5))
        self.text_entry = tk.Entry(control_frame, width=20, font=("Arial", 11))
        self.text_entry.insert(0, self.current_text)
        self.text_entry.pack(side="left", padx=5)
        self.text_entry.bind("<KeyRelease>", self.update_text_preview)

        # Выбор цвета
        btn_color = tk.Button(
            control_frame,
            text="🎨 Цвет текста",
            command=self.choose_color,
            font=("Arial", 11),
            bg="#2196F3",
            fg="white",
            padx=15,
            pady=8
        )
        btn_color.pack(side="left", padx=10)

        # Размер шрифта
        tk.Label(control_frame, text="Размер:", bg="#f0f0f0", font=("Arial", 10)).pack(side="left", padx=(20, 5))
        self.size_spinbox = tk.Spinbox(control_frame, from_=8, to=200, width=5, font=("Arial", 11))
        self.size_spinbox.delete(0, "end")
        self.size_spinbox.insert(0, self.font_size)
        self.size_spinbox.pack(side="left", padx=5)
        self.size_spinbox.bind("<<Changed>>", self.update_font_size)

        # Кнопка очистки
        btn_clear = tk.Button(
            control_frame,
            text="🗑 Очистить",
            command=self.clear_text,
            font=("Arial", 11),
            bg="#f44336",
            fg="white",
            padx=15,
            pady=8
        )
        btn_clear.pack(side="left", padx=10)

        # Кнопка сохранения
        btn_save = tk.Button(
            control_frame,
            text="💾 Сохранить",
            command=self.save_image,
            font=("Arial", 11),
            bg="#FF9800",
            fg="white",
            padx=15,
            pady=8
        )
        btn_save.pack(side="right", padx=10)

        # Canvas для отображения изображения
        self.canvas = tk.Canvas(self.root, bg="#cccccc")
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)

        # Привязка события клика
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Инструкция
        self.status_label = tk.Label(
            self.root,
            text="Загрузите изображение и кликните по нему, чтобы добавить текст",
            bg="#fff3cd",
            font=("Arial", 10),
            pady=5
        )
        self.status_label.pack(fill="x", side="bottom")

    def load_image(self):
        """Загрузка изображения из файла"""
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[
                ("Изображения", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                ("Все файлы", "*.*")
            ]
        )

        if file_path:
            try:
                self.original_image = Image.open(file_path)
                # Конвертируем в RGB если нужно
                if self.original_image.mode in ("RGBA", "P"):
                    self.original_image = self.original_image.convert("RGB")
                self.text_positions = []  # Очищаем позиции текста
                self.display_on_canvas()
                self.status_label.config(text=f"Загружено: {os.path.basename(file_path)}")
            except Exception as e:
                self.status_label.config(text=f"Ошибка загрузки: {e}")

    def display_on_canvas(self):
        """Отображение изображения на canvas"""
        if self.original_image is None:
            return

        # Масштабируем изображение под размер canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        # Если canvas ещё не отображён, используем размеры по умолчанию
        if canvas_width < 100:
            canvas_width = 960
            canvas_height = 600

        # Вычисляем новый размер с сохранением пропорций
        img_width, img_height = self.original_image.size
        ratio = min(canvas_width / img_width, canvas_height / img_height)
        new_width = int(img_width * ratio)
        new_height = int(img_height * ratio)

        # Масштабируем изображение
        display_img = self.original_image.copy()
        display_img.thumbnail((new_width, new_height), Image.Resampling.LANCZOS)

        # Добавляем текст на изображение
        display_img = self.render_text_on_image(display_img)

        # Конвертируем для tkinter
        self.display_image = ImageTk.PhotoImage(display_img)

        # Очищаем canvas и отображаем изображение
        self.canvas.delete("all")
        x = (canvas_width - new_width) // 2
        y = (canvas_height - new_height) // 2
        self.canvas_image = self.canvas.create_image(x, y, anchor="nw", image=self.display_image)

        # Сохраняем размеры для расчёта позиций
        self.image_offset = (x, y)
        self.scaled_size = (new_width, new_height)

    def render_text_on_image(self, img):
        """Наложение текста на изображение"""
        draw = ImageDraw.Draw(img)

        # Пытаемся загрузить шрифт, иначе используем default
        try:
            font = ImageFont.truetype("arial.ttf", self.font_size)
        except:
            font = ImageFont.load_default()

        for x, y, text, color in self.text_positions:
            draw.text((x, y), text, fill=color, font=font)

        return img

    def on_canvas_click(self, event):
        """Обработка клика по canvas"""
        if self.original_image is None:
            self.status_label.config(text="Сначала загрузите изображение!")
            return

        # Получаем координаты клика относительно изображения
        offset_x, offset_y = self.image_offset
        scaled_width, scaled_height = self.scaled_size

        click_x = event.x - offset_x
        click_y = event.y - offset_y

        # Проверяем, что клик внутри изображения
        if 0 <= click_x <= scaled_width and 0 <= click_y <= scaled_height:
            # Масштабируем координаты обратно к оригинальному размеру
            img_width, img_height = self.original_image.size
            scale_x = img_width / scaled_width
            scale_y = img_height / scaled_height

            orig_x = int(click_x * scale_x)
            orig_y = int(click_y * scale_y)

            # Получаем текст из поля ввода
            text = self.text_entry.get().strip()
            if not text:
                text = simpledialog.askstring("Ввод текста", "Введите текст:")
                if not text:
                    return

            # Добавляем текст в список
            self.text_positions.append((orig_x, orig_y, text, self.text_color))

            # Перерисовываем изображение
            self.display_on_canvas()
            self.status_label.config(text=f"Добавлен текст: '{text}'")
        else:
            self.status_label.config(text="Клик вне изображения!")

    def update_text_preview(self, event=None):
        """Обновление текста для предпросмотра (опционально)"""
        self.current_text = self.text_entry.get()

    def choose_color(self):
        """Выбор цвета текста"""
        color = colorchooser.askcolor(title="Выберите цвет текста", color=self.text_color)
        if color[1]:
            self.text_color = color[1]
            self.status_label.config(text=f"Выбран цвет: {self.text_color}")

    def update_font_size(self, event=None):
        """Обновление размера шрифта"""
        try:
            self.font_size = int(self.size_spinbox.get())
        except ValueError:
            self.font_size = 24

    def clear_text(self):
        """Очистка всех текстовых элементов"""
        if self.text_positions:
            self.text_positions = []
            self.display_on_canvas()
            self.status_label.config(text="Все текстовые элементы удалены")
        else:
            self.status_label.config(text="Нет текста для удаления")

    def save_image(self):
        """Сохранение изображения с наложенным текстом"""
        if self.original_image is None:
            self.status_label.config(text="Нет изображения для сохранения!")
            return

        file_path = filedialog.asksaveasfilename(
            title="Сохранить изображение",
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg *.jpeg"),
                ("Все файлы", "*.*")
            ]
        )

        if file_path:
            try:
                # Создаём копию и накладываем текст
                result_img = self.original_image.copy()
                result_img = self.render_text_on_image(result_img)
                result_img.save(file_path)
                self.status_label.config(text=f"Сохранено: {os.path.basename(file_path)}")
            except Exception as e:
                self.status_label.config(text=f"Ошибка сохранения: {e}")


def main():
    root = tk.Tk()
    app = ImageTextApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
