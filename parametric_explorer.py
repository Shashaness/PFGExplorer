import tkinter as tk
import math


class ParametricExplorer:
    def __init__(self, root):
        self.root = root
        self.root.title("3D Parametric Explorer")

        self.width = 1000
        self.height = 750

        self.control_frame = tk.Frame(root)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="black")
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.zoom = 120
        self.rot_x = 0.8
        self.rot_y = 0.3
        self.last_mouse = None

        self.ax = tk.DoubleVar(value=1.0)
        self.ay = tk.DoubleVar(value=1.0)
        self.az = tk.DoubleVar(value=1.0)

        self.px = tk.DoubleVar(value=0.0)
        self.py = tk.DoubleVar(value=0.0)
        self.pz = tk.DoubleVar(value=0.0)

        self.turns = tk.DoubleVar(value=8.0)
        self.steps = tk.IntVar(value=1200)

        self.build_controls()
        self.points = self.generate_points()

        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<ButtonPress-1>", self.mouse_down)
        self.canvas.bind("<B1-Motion>", self.mouse_drag)
        self.canvas.bind("<MouseWheel>", self.mouse_wheel)
        self.canvas.bind("<Button-4>", self.mouse_wheel_linux)
        self.canvas.bind("<Button-5>", self.mouse_wheel_linux)

        self.draw()

    def build_controls(self):
        title = tk.Label(
            self.control_frame,
            text="Parametric Controls",
            font=("Arial", 15, "bold")
        )
        title.pack(pady=(0, 10))

        self.add_slider("X frequency ax", self.ax, 0.1, 10.0)
        self.add_slider("Y frequency ay", self.ay, 0.1, 10.0)
        self.add_slider("Z frequency az", self.az, 0.1, 10.0)

        self.add_slider("X phase px", self.px, -math.pi, math.pi)
        self.add_slider("Y phase py", self.py, -math.pi, math.pi)
        self.add_slider("Z phase pz", self.pz, -math.pi, math.pi)

        self.add_slider("Turns", self.turns, 1.0, 30.0)

        reset = tk.Button(
            self.control_frame,
            text="Reset View",
            command=self.reset_view
        )
        reset.pack(fill=tk.X, pady=10)

        redraw = tk.Button(
            self.control_frame,
            text="Redraw",
            command=self.update_curve
        )
        redraw.pack(fill=tk.X)

        help_text = (
            "Mouse drag: rotate\n"
            "Mouse wheel: zoom\n\n"
            "Equations:\n"
            "x = sin(ax*t + px)\n"
            "y = cos(ay*t + py)\n"
            "z = sin(az*t + pz)"
        )

        label = tk.Label(
            self.control_frame,
            text=help_text,
            justify=tk.LEFT,
            font=("Arial", 11)
        )
        label.pack(pady=12, anchor="w")

    def add_slider(self, label, variable, min_value, max_value):
        tk.Label(self.control_frame, text=label).pack(anchor="w")

        slider = tk.Scale(
            self.control_frame,
            variable=variable,
            from_=min_value,
            to=max_value,
            resolution=0.01,
            orient=tk.HORIZONTAL,
            length=220,
            command=lambda event: self.update_curve()
        )
        slider.pack(anchor="w", pady=(0, 8))

    def generate_points(self):
        points = []

        turns = self.turns.get()
        steps = self.steps.get()

        t_min = 0
        t_max = turns * 2 * math.pi

        ax = self.ax.get()
        ay = self.ay.get()
        az = self.az.get()

        px = self.px.get()
        py = self.py.get()
        pz = self.pz.get()

        for i in range(steps + 1):
            t = t_min + (t_max - t_min) * i / steps

            x = math.sin(ax * t + px)
            y = math.cos(ay * t + py)
            z = math.sin(az * t + pz)

            points.append((x, y, z))

        return points

    def rotate_point(self, x, y, z):
        cos_x = math.cos(self.rot_x)
        sin_x = math.sin(self.rot_x)

        y, z = (
            y * cos_x - z * sin_x,
            y * sin_x + z * cos_x
        )

        cos_y = math.cos(self.rot_y)
        sin_y = math.sin(self.rot_y)

        x, z = (
            x * cos_y + z * sin_y,
            -x * sin_y + z * cos_y
        )

        return x, y, z

    def project_point(self, x, y, z):
        x, y, z = self.rotate_point(x, y, z)

        distance = 5
        factor = distance / (distance + z)

        screen_x = self.width / 2 + x * self.zoom * factor
        screen_y = self.height / 2 - y * self.zoom * factor

        return screen_x, screen_y

    def draw_axes(self):
        axis_length = 1.75

        axes = [
            ((0, 0, 0), (axis_length, 0, 0), "red", "X"),
            ((0, 0, 0), (0, axis_length, 0), "green", "Y"),
            ((0, 0, 0), (0, 0, axis_length), "cyan", "Z"),
        ]

        for start, end, color, label in axes:
            x1, y1 = self.project_point(*start)
            x2, y2 = self.project_point(*end)

            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=2)
            self.canvas.create_text(x2, y2, text=label, fill=color, anchor="w")

    def draw(self):
        self.canvas.delete("all")

        self.draw_axes()

        projected = [self.project_point(*p) for p in self.points]

        for i in range(len(projected) - 1):
            x1, y1 = projected[i]
            x2, y2 = projected[i + 1]

            self.canvas.create_line(
                x1, y1,
                x2, y2,
                fill="white",
                width=2
            )

        self.canvas.create_text(
            10,
            10,
            text="3D Parametric Explorer",
            fill="white",
            anchor="nw",
            font=("Arial", 15, "bold")
        )

        formula = (
            f"x = sin({self.ax.get():.2f}t + {self.px.get():.2f})\n"
            f"y = cos({self.ay.get():.2f}t + {self.py.get():.2f})\n"
            f"z = sin({self.az.get():.2f}t + {self.pz.get():.2f})"
        )

        self.canvas.create_text(
            10,
            40,
            text=formula,
            fill="white",
            anchor="nw",
            font=("Arial", 12)
        )

    def update_curve(self):
        self.points = self.generate_points()
        self.draw()

    def reset_view(self):
        self.zoom = 120
        self.rot_x = 0.8
        self.rot_y = 0.3
        self.draw()

    def on_resize(self, event):
        self.width = event.width
        self.height = event.height
        self.draw()

    def mouse_down(self, event):
        self.last_mouse = (event.x, event.y)

    def mouse_drag(self, event):
        if self.last_mouse is None:
            return

        last_x, last_y = self.last_mouse
        dx = event.x - last_x
        dy = event.y - last_y

        self.rot_y += dx * 0.01
        self.rot_x += dy * 0.01

        self.last_mouse = (event.x, event.y)
        self.draw()

    def mouse_wheel(self, event):
        if event.delta > 0:
            self.zoom *= 1.1
        else:
            self.zoom /= 1.1

        self.draw()

    def mouse_wheel_linux(self, event):
        if event.num == 4:
            self.zoom *= 1.1
        elif event.num == 5:
            self.zoom /= 1.1

        self.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = ParametricExplorer(root)
    root.mainloop()