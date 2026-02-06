import tkinter as tk
import math
import time

POINTS = 72


class Oval:
    def __init__(self, rx, ry, color):
        self.rx = rx
        self.ry = ry
        self.color = color


class System:
    def __init__(self, root):
        self.root = root
        self.root.title("5 режимов — непрерывное вращение")

        main = tk.Frame(root)
        main.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(main, bg="white")
        self.canvas.pack(side="left", fill="both", expand=True)

        ctrl_box = tk.Frame(main, width=260)
        ctrl_box.pack(side="right", fill="y")

        self.ctrl_canvas = tk.Canvas(ctrl_box, width=260)
        self.ctrl_canvas.pack(side="left", fill="y")

        scrollbar = tk.Scrollbar(
            ctrl_box, orient="vertical", command=self.ctrl_canvas.yview
        )
        scrollbar.pack(side="right", fill="y")
        self.ctrl_canvas.configure(yscrollcommand=scrollbar.set)

        self.ctrl_frame = tk.Frame(self.ctrl_canvas)
        self.ctrl_canvas.create_window((0, 0), window=self.ctrl_frame, anchor="nw")
        self.ctrl_frame.bind(
            "<Configure>",
            lambda e: self.ctrl_canvas.configure(
                scrollregion=self.ctrl_canvas.bbox("all")
            ),
        )

        # Центр всей системы
        self.cx, self.cy = 350, 350

        # Параметры овалов
        self.big = Oval(160, 120, "blue")
        self.mid = Oval(100, 70, "green")
        self.small = Oval(45, 30, "red")

        # Текущие углы (в радианах)
        self.angles = [0.0, 0.0, 0.0, 0.0, 0.0]  # [вращение большого, траектория вращения среднего, вращение среднего, траектория вращения малого, вращение малого]

        # Время последнего обновления
        self.last_time = time.time()

        # Флаг анимации (да или нет)
        self.animation_running = True

        self.create_ui()
        self.update()

    # Интерфейс
    def create_ui(self):
        self.v = [tk.DoubleVar() for _ in range(5)]
        labels = [
            "Большой овал — скорость вращения",
            "Средний овал — скорость вращения по траектории",
            "Средний овал — скорость вращения",
            "Малый овал — скорость вращения по траектории",
            "Малый овал — скорость вращения",
        ]

        for i, (text, var) in enumerate(zip(labels, self.v)):
            var.set(0)  # начальные значения скорости (градусы в секунду)
            scale = tk.Scale(
                self.ctrl_frame,
                from_=-180,
                to=180,
                orient="horizontal",
                label=text,
                length=220,
                variable=var,
                resolution=1,
            )
            scale.pack(padx=10, pady=8)

        # Кнопки управления
        btn_frame = tk.Frame(self.ctrl_frame)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Старт", command=self.start_animation,
                  width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Стоп", command=self.stop_animation,
                  width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Сброс", command=self.reset_angles,
                  width=10).pack(side=tk.LEFT, padx=5)

    def start_animation(self):
        self.animation_running = True
        self.last_time = time.time()
        self.update()

    def stop_animation(self):
        self.animation_running = False

    def reset_angles(self):
        self.angles = [0.0, 0.0, 0.0, 0.0, 0.0]
        for var in self.v:
            var.set(0)
        self.update_display()

    # Геометрия
    def rotate(self, x, y, a):
        """Поворот точки (x, y) на угол a (в радианах)"""
        ca, sa = math.cos(a), math.sin(a)
        return x * ca - y * sa, x * sa + y * ca

    def ellipse_points(self, rx, ry, cx=0, cy=0, angle=0):
        """Точки эллипса с центром (cx, cy), повернутого на нектоторый угол angle"""
        points = []
        for i in range(POINTS):
            t = 2 * math.pi * i / POINTS
            x = rx * math.cos(t)
            y = ry * math.sin(t)
            # Поворачиваем и переносим
            if angle != 0:
                x, y = self.rotate(x, y, angle)
            points.append((cx + x, cy + y))
        return points

    #Основная логика
    def update_display(self):
        """Обновление отображения на основе текущих углов"""
        self.canvas.delete("all")

        big_rot = self.angles[0]
        mid_orbit = self.angles[1]
        mid_rot = self.angles[2]
        small_orbit = self.angles[3]
        small_rot = self.angles[4]

        #Большой овал
        big_cx, big_cy = self.cx, self.cy

        # Отрисовка большого овала
        big_points = self.ellipse_points(self.big.rx, self.big.ry, big_cx, big_cy, big_rot)
        self.canvas.create_polygon(big_points, outline=self.big.color, fill="", width=2)

        #Средний овал
        # Центр среднего овала движется по эллипсу, заданному большим овалом
        rel_mid_x = self.big.rx * math.cos(mid_orbit)
        rel_mid_y = self.big.ry * math.sin(mid_orbit)

        # Поворачиваем эту точку относительно центра большого овала
        rot_mid_x, rot_mid_y = self.rotate(rel_mid_x, rel_mid_y, big_rot)

        # Центр среднего овала
        mid_cx = big_cx + rot_mid_x
        mid_cy = big_cy + rot_mid_y

        # Отрисовка среднего овала
        mid_points = self.ellipse_points(self.mid.rx, self.mid.ry, mid_cx, mid_cy, mid_rot)
        self.canvas.create_polygon(mid_points, outline=self.mid.color, fill="", width=2)

        #Малый овал
        # Центр малого овала движется по эллипсу, заданному средним овалом
        rel_small_x = self.mid.rx * math.cos(small_orbit)
        rel_small_y = self.mid.ry * math.sin(small_orbit)

        # Поворачиваем относительно центра среднего овала
        rot_small_x, rot_small_y = self.rotate(rel_small_x, rel_small_y, mid_rot)

        # Центр малого овала
        small_cx = mid_cx + rot_small_x
        small_cy = mid_cy + rot_small_y

        # Отрисовка малого овала
        small_points = self.ellipse_points(self.small.rx, self.small.ry, small_cx, small_cy, small_rot)
        self.canvas.create_polygon(small_points, outline=self.small.color, fill="", width=2)

        # Визуализация связей центров овалов для наглядности
        # Точки центров
        self.canvas.create_oval(big_cx - 3, big_cy - 3, big_cx + 3, big_cy + 3, fill="black", outline="")
        self.canvas.create_oval(mid_cx - 3, mid_cy - 3, mid_cx + 3, mid_cy + 3, fill="black", outline="")
        self.canvas.create_oval(small_cx - 3, small_cy - 3, small_cx + 3, small_cy + 3, fill="black", outline="")

        # Линии, показывающие связи
        self.canvas.create_line(big_cx, big_cy, mid_cx, mid_cy, fill="gray", dash=(2, 2))
        self.canvas.create_line(mid_cx, mid_cy, small_cx, small_cy, fill="gray", dash=(2, 2))

        # Отображение текущих углов
        info_text = f"Углы (радианы):\n"
        info_text += f"Большой: {big_rot:.2f}\n"
        info_text += f"Средний орбита: {mid_orbit:.2f}\n"
        info_text += f"Средний вращ: {mid_rot:.2f}\n"
        info_text += f"Малый орбита: {small_orbit:.2f}\n"
        info_text += f"Малый вращ: {small_rot:.2f}"

        self.canvas.create_text(50, 50, text=info_text, anchor="nw", font=("Arial", 10), fill="black")

    def update(self):
        """Основной цикл анимации"""
        if self.animation_running:
            current_time = time.time()
            dt = current_time - self.last_time  # время в секундах

            # Обновляем углы на основе заданных слайдерами скоростей
            for i in range(5):
                speed_deg_per_sec = self.v[i].get()  # скорость в градусах/сек
                speed_rad_per_sec = math.radians(speed_deg_per_sec)  # в радианах/сек
                self.angles[i] += speed_rad_per_sec * dt

            # Нормализуем углы, чтобы не выходить за разумные пределы
            for i in range(5):
                self.angles[i] %= (2 * math.pi)

            self.last_time = current_time

        # Обновляем отображение
        self.update_display()

        # Планируем следующий кадр
        if self.animation_running:
            self.root.after(16, self.update)


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1000x700")
    System(root)
    root.mainloop()