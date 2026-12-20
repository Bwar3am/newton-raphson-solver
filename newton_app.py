import math
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk
import numpy as np
import sympy as sp
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


def parse_function(text):
    x = sp.Symbol("x")
    expr = sp.sympify(text.replace("^", "**"), locals={"x": x})
    derivative = sp.diff(expr, x)
    f = sp.lambdify(x, expr, "numpy")
    df = sp.lambdify(x, derivative, "numpy")
    return expr, derivative, f, df


def newton_raphson(f, df, x0, tol, max_iter):
    rows = []
    x = x0
    status = "max_iter"
    for i in range(1, max_iter + 1):
        fx = float(f(x))
        dfx = float(df(x))
        if abs(dfx) < 1e-14:
            status = "zero_derivative"
            break
        x_next = x - fx / dfx
        error = abs(x_next - x)
        rows.append((i, x, fx, dfx, x_next, error))
        x = x_next
        if error < tol:
            status = "converged"
            break
        if not math.isfinite(x) or abs(x) > 1e12:
            status = "diverged"
            break
    return {"rows": rows, "status": status, "root": x}


def order_of_convergence(rows):
    errors = [r[5] for r in rows if r[5] > 1e-14]
    if len(errors) < 3:
        return None
    e1, e2, e3 = errors[-3:]
    denominator = math.log(e2 / e1)
    if denominator == 0:
        return None
    return math.log(e3 / e2) / denominator


STATUS_TEXT = {
    "converged": "Converged",
    "max_iter": "Did not converge: maximum iterations reached",
    "zero_derivative": "Stopped: derivative is zero, try another initial guess",
    "diverged": "Diverged: values are growing without bound",
}

BG = "#2b2b2b"


def style_axes(fig, ax):
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#888888")
    ax.grid(True, alpha=0.2)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Newton-Raphson Solver")
        self.geometry("1150x720")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_left_panel()
        self.build_right_panel()

    def build_left_panel(self):
        panel = ctk.CTkFrame(self, width=280)
        panel.grid(row=0, column=0, sticky="ns", padx=10, pady=10)

        ctk.CTkLabel(panel, text="Inputs", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(15, 10))

        ctk.CTkLabel(panel, text="Function f(x)").pack(anchor="w", padx=15)
        self.function_entry = ctk.CTkEntry(panel, width=250)
        self.function_entry.insert(0, "x**3 - 2*x - 5")
        self.function_entry.pack(padx=15, pady=(0, 10))

        ctk.CTkLabel(panel, text="Initial guess x0").pack(anchor="w", padx=15)
        self.x0_entry = ctk.CTkEntry(panel, width=250)
        self.x0_entry.insert(0, "2")
        self.x0_entry.pack(padx=15, pady=(0, 10))

        ctk.CTkLabel(panel, text="Tolerance").pack(anchor="w", padx=15)
        self.tol_entry = ctk.CTkEntry(panel, width=250)
        self.tol_entry.insert(0, "1e-8")
        self.tol_entry.pack(padx=15, pady=(0, 10))

        ctk.CTkLabel(panel, text="Maximum iterations").pack(anchor="w", padx=15)
        self.iter_entry = ctk.CTkEntry(panel, width=250)
        self.iter_entry.insert(0, "50")
        self.iter_entry.pack(padx=15, pady=(0, 15))

        ctk.CTkButton(panel, text="Solve", command=self.solve).pack(padx=15, pady=5)

        self.message_label = ctk.CTkLabel(panel, text="", text_color="#ff6b6b", wraplength=240, justify="left")
        self.message_label.pack(padx=15, pady=10)

        self.derivative_label = ctk.CTkLabel(panel, text="", wraplength=240, justify="left")
        self.derivative_label.pack(padx=15, pady=5)

    def build_right_panel(self):
        right = ctk.CTkFrame(self)
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)

        self.tabs = ctk.CTkTabview(right)
        self.tabs.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        plot_tab = self.tabs.add("Plot")
        table_tab = self.tabs.add("Table")
        error_tab = self.tabs.add("Error")

        self.plot_fig = Figure(figsize=(6, 4))
        self.plot_ax = self.plot_fig.add_subplot(111)
        style_axes(self.plot_fig, self.plot_ax)
        self.plot_canvas = FigureCanvasTkAgg(self.plot_fig, master=plot_tab)
        self.plot_canvas.get_tk_widget().pack(fill="both", expand=True)

        self.error_fig = Figure(figsize=(6, 4))
        self.error_ax = self.error_fig.add_subplot(111)
        style_axes(self.error_fig, self.error_ax)
        self.error_canvas = FigureCanvasTkAgg(self.error_fig, master=error_tab)
        self.error_canvas.get_tk_widget().pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#333333", fieldbackground="#333333", foreground="white", rowheight=26)
        style.configure("Treeview.Heading", background="#444444", foreground="white")

        columns = ("n", "x_n", "f(x_n)", "f'(x_n)", "x_n+1", "error")
        self.table = ttk.Treeview(table_tab, columns=columns, show="headings")
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, anchor="center", width=120)
        self.table.pack(fill="both", expand=True)

        self.summary_label = ctk.CTkLabel(right, text="", font=ctk.CTkFont(size=14), justify="left")
        self.summary_label.grid(row=1, column=0, sticky="w", padx=15, pady=(0, 10))

    def solve(self):
        self.message_label.configure(text="")
        try:
            expr, derivative, f, df = parse_function(self.function_entry.get())
            x0 = float(self.x0_entry.get())
            tol = float(self.tol_entry.get())
            max_iter = int(self.iter_entry.get())
            if tol <= 0 or max_iter <= 0:
                raise ValueError("Tolerance and iterations must be positive")
            result = newton_raphson(f, df, x0, tol, max_iter)
        except Exception as error:
            self.message_label.configure(text="Error: " + str(error))
            return

        self.derivative_label.configure(text="f'(x) = " + str(derivative))
        self.fill_table(result["rows"])
        self.draw_plot(f, x0, result["rows"])
        self.draw_error(result["rows"])

        order = order_of_convergence(result["rows"])
        order_text = "n/a" if order is None else "{:.2f}".format(order)
        self.summary_label.configure(
            text="Status: {}\nRoot: {:.10f}\nIterations: {}\nEstimated order of convergence: {}".format(
                STATUS_TEXT[result["status"]], result["root"], len(result["rows"]), order_text
            )
        )

    def fill_table(self, rows):
        for item in self.table.get_children():
            self.table.delete(item)
        for row in rows:
            self.table.insert("", "end", values=(row[0],) + tuple("{:.8g}".format(v) for v in row[1:]))

    def draw_plot(self, f, x0, rows):
        ax = self.plot_ax
        ax.clear()
        style_axes(self.plot_fig, ax)
        if not rows:
            self.plot_canvas.draw()
            return

        points = [x0] + [r[4] for r in rows]
        finite_points = [p for p in points if math.isfinite(p) and abs(p) < 1e6]
        low = min(finite_points)
        high = max(finite_points)
        margin = max((high - low) * 0.3, 1.0)
        xs = np.linspace(low - margin, high + margin, 500)

        try:
            with np.errstate(all="ignore"):
                ys = np.broadcast_to(np.asarray(f(xs), dtype=float), xs.shape)
            ax.plot(xs, ys, color="#4da6ff", label="f(x)")
        except Exception:
            pass

        ax.axhline(0, color="white", linewidth=0.8)
        for row in rows:
            xn, fxn, x_next = row[1], row[2], row[4]
            if not (math.isfinite(x_next) and abs(x_next) < 1e6):
                continue
            ax.plot([xn, x_next], [fxn, 0], color="#ffb84d", linewidth=1)
            ax.plot([x_next, x_next], [0, float(f(x_next))], color="#888888", linestyle="--", linewidth=0.8)
            ax.plot(xn, fxn, "o", color="#ff6b6b", markersize=4)

        ax.set_xlabel("x")
        ax.set_ylabel("f(x)")
        ax.set_title("Newton-Raphson steps")
        self.plot_canvas.draw()

    def draw_error(self, rows):
        ax = self.error_ax
        ax.clear()
        style_axes(self.error_fig, ax)
        valid = [(r[0], r[5]) for r in rows if r[5] > 0]
        if valid:
            ax.semilogy([v[0] for v in valid], [v[1] for v in valid], "o-", color="#4dff88")
        ax.set_xlabel("Iteration")
        ax.set_ylabel("|x_n+1 - x_n|")
        ax.set_title("Error per iteration")
        self.error_canvas.draw()


if __name__ == "__main__":
    app = App()
    app.mainloop()