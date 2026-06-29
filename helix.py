import tkinter as tk
import math


class HelixViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Helix Viewer: x=sin(t), y=cos(t), z=t")

        self.width = 900
        self.height = 700

        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.zoom = 90
        self.rot_x = 0.8
        self.rot_y = 0.2
        self.last_mouse = None

        self.points = self.generate_helix()

        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<ButtonPress-1>", self.mouse_down)
        self.canvas.bind("<B1-Motion>", self.mouse_drag)
        self.canvas.bind("<MouseWheel>", self.mouse_wheel)      # Windows/macOS
        self.canvas.bind("<Button-4>", self.mouse_wheel_linux)  # Linux up
        self.canvas.bind("<Button-5>", self.mouse_wheel_linux)  # Linux down

        self.draw()

    def generate_helix(self):
        points = []
        turns = 8
        steps = 900

        t_min = 0
        t_max = turns * 2 * math.pi

        for i in range(steps + 1):
            t = t_min + (t_max - t_min) * i / steps

            x = math.sin(t)
            y = math.cos(t)
            z = t / (2 * math.pi)   # linear time, scaled down

            points.append((x, y, z))

        return points

    def rotate_point(self, x, y, z):
        # Rotate around X axis
        cos_x = math.cos(self.rot_x)
        sin_x = math.sin(self.rot_x)

        y, z = (
            y * cos_x - z * sin_x,
            y * sin_x + z * cos_x
        )

        # Rotate around Y axis
        cos_y = math.cos(self.rot_y)
        sin_y = math.sin(self.rot_y)

        x, z = (
            x * cos_y + z * sin_y,
            -x * sin_y + z * cos_y
        )

        return x, y, z

    def project_point(self, x, y, z):
        x, y, z = self.rotate_point(x, y, z)

        # Center the helix vertically around z
        z -= 4

        # Simple perspective projection
        distance = 8
        factor = distance / (distance + z)

        screen_x = self.width / 2 + x * self.zoom * factor
        screen_y = self.height / 2 - y * self.zoom * factor

        return screen_x, screen_y

    def draw_axes(self):
        axis_length = 2.0
        axes = [
            ((0, 0, 0), (axis_length, 0, 0), "red", "X"),
            ((0, 0, 0), (0, axis_length, 0), "green", "Y"),
            ((0, 0, 0), (0, 0, axis_length), "cyan", "Z / time"),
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
                x1, y1, x2, y2,
                fill="white",
                width=2
            )

        self.canvas.create_text(
            10, 10,
            text="Drag mouse to rotate | Mouse wheel to zoom | X=sin(t), Y=cos(t), Z=time",
            fill="white",
            anchor="nw",
            font=("Arial", 13)
        )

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
    app = HelixViewer(root)
    root.mainloop()
