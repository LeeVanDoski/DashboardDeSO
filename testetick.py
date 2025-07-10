import ctypes
import tkinter as tk
from tkinter import ttk
import threading
import queue
import time

import matplotlib
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class Sistema(ctypes.Structure):
    _fields_ = [
        ("cpu_global", ctypes.c_int * 8),
        ("cpu_s", (ctypes.c_int * 8) * 16),
        ("mem_tot", ctypes.c_char_p),
        ("uptime", ctypes.c_float),
        ("ticks", ctypes.c_long),
    ]

class Processo(ctypes.Structure):
    pass

Processo._fields_ = [
    ("PID", ctypes.c_char_p),
    ("nome", ctypes.c_char_p),
    ("status", ctypes.c_char_p),
    ("kthread", ctypes.c_char_p),
    ("thread", ctypes.c_char_p),
    ("vmsize", ctypes.c_char_p),
    ("vmrss", ctypes.c_char_p),
    ("vmswap", ctypes.c_char_p),
    ("user", ctypes.c_char_p),
    ("vmdata", ctypes.c_char_p),
    ("vmstk", ctypes.c_char_p),
    ("vmexe", ctypes.c_char_p),
    ("vmpte", ctypes.c_char_p),
    ("vmlib", ctypes.c_char_p),
    ("utime", ctypes.c_long),
    ("stime", ctypes.c_long),
    ("cutime", ctypes.c_long),
    ("cstime", ctypes.c_long),
    ("starttime", ctypes.c_long),
    ("prox", ctypes.POINTER(Processo)),
]


lib = ctypes.CDLL("./libdashboard.so")
lib.armazena_info.restype = ctypes.POINTER(Processo)
lib.armazena_globais.restype = ctypes.POINTER(Sistema)
lib.libera_processos.argtypes = [ctypes.POINTER(Processo)]
lib.libera_sistema.argtypes = [ctypes.POINTER(Sistema)]


def decode(s):
    if not s:
        return ""
    try:
        return s.decode('utf-8', errors='ignore')
    except:
        return s.decode('latin-1', errors='ignore')

#THREADS PRA COLETA DOS DADOS
class ColetorDados(threading.Thread):
    def __init__(self, data_queue):
        super().__init__()
        self.data_queue = data_queue
        self.running = True
        self.daemon = True

    def run(self):
        while self.running:
            try:
                processos_ptr = lib.armazena_info()
                processos = []
                p = processos_ptr
                while p:
                    proc = p.contents
                    pid = decode(proc.PID)
                    nome = decode(proc.nome)
                    status = decode(proc.status)
                    user = decode(proc.user)
                    thread_u = decode(proc.thread)
                    kthread = decode(proc.kthread)
                    vmrss_kb = 0
                    if proc.vmrss:
                        try:
                            vmrss_kb = int(decode(proc.vmrss).split()[0])
                        except:
                            vmrss_kb = 0
                    utime = proc.utime
                    stime = proc.stime
                    starttime = proc.starttime
                    processos.append({
                        'PID': pid,
                        'nome': nome,
                        'status': status,
                        'user': user,
                        'thread_u': thread_u,
                        'kthread': kthread,
                        'vmrss_kb': vmrss_kb,
                        'utime': utime,
                        'stime': stime,
                        'starttime': starttime
                    })
                    p = proc.prox

                sistema_ptr = lib.armazena_globais()
                sistema_raw = sistema_ptr.contents
                sistema = {
                    'cpu_global': list(sistema_raw.cpu_global),
                    'mem_tot_str': decode(sistema_raw.mem_tot),
                    'uptime': sistema_raw.uptime,
                    'ticks': sistema_raw.ticks
                }

                self.data_queue.put((processos, sistema))
                lib.libera_processos(processos_ptr)
                lib.libera_sistema(sistema_ptr)

            except Exception as e:
                print(f"Erro na coleta: {e}")
            time.sleep(2)

    def stop(self):
        self.running = False



# === GUI Principal ===
class DashboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dashboard de Processos")
        self.root.geometry("1400x700")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # inicializa lista de dados de RAM
        self.cpu_data = [0] * 50

        self.data_queue = queue.Queue()
        self.coletor = ColetorDados(self.data_queue)
        self.coletor.start()

        self.create_widgets()
        self.update_interface()

    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        # Aba Processos
        self.proc_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.proc_frame, text="Processos")
        cols_p = (
            "PID", "Name", "Status", "User", "User Threads", "Kernel Threads",
            "Memória RAM", "% de Memória", "Tempo de Processo", "Tempo de Sistema", "Total Jiffs CPU ", "Uso CPU histórica"
        )
        self.processos_tree = ttk.Treeview(
            self.proc_frame, columns=cols_p, show="headings"
        )
        for c in cols_p:
            self.processos_tree.heading(c, text=c)
        self.processos_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Aba Sistema
        self.sist_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sist_frame, text="Sistema")
        cols_s = ("Campo", "Valor", "Soma - Valor")
        self.sistema_tree = ttk.Treeview(
            self.sist_frame, columns=cols_s, show="headings"
        )
        for c in cols_s:
            self.sistema_tree.heading(c, text=c)
        self.sistema_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Nova Aba: Gráfico de RAM
        self.ram_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.ram_frame, text="RAM (50 pontos)")

        # Figura Matplotlib
        self.fig = Figure(figsize=(5, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.line, = self.ax.plot(range(50), self.cpu_data)
        self.ax.set_ylim(0, 100)       # CPU em % normalmente fica 0–100
        self.ax.set_xlim(0, 49)
        self.ax.get_xaxis().set_visible(False)

        # Canvas Tk
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.ram_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update_interface(self):
        try:
            while not self.data_queue.empty():
                processos, sistema = self.data_queue.get_nowait()
                cpu_vals = sistema['cpu_global']
                total_cpu = sum(cpu_vals)
                try:
                    mem_total_kb = int(sistema['mem_tot_str'].split()[0])
                except:
                    mem_total_kb = 1

                uptime = sistema.get('uptime', 0)
                ticks = sistema.get('ticks', 100)

                self.processos_tree.delete(*self.processos_tree.get_children())
                for p in processos:
                    mem_pct = p['vmrss_kb'] / mem_total_kb * 100 if mem_total_kb > 0 else 0

                    cpu_val = total_cpu
                    starttime = p.get('starttime', 0)
                    den = uptime - (starttime / ticks)
                    uso_cpu = 100 * (cpu_val / (den*ticks)) if den > 0 else 0

                    utime = p['utime']
                    stime = p['stime']
                    cpu_hist = ((utime +stime))/(cpu_val/1000000)

                    self.processos_tree.insert("", "end", values=(
                        p['PID'], p['nome'], p['status'], p['user'], p['thread_u'], p['kthread'],
                        f"{p['vmrss_kb']} KB", f"{mem_pct:.2f}%", p['utime'], p['stime'], cpu_val, f"{cpu_hist:.2f}/mi de jiffs"
                    ))

                self.sistema_tree.delete(*self.sistema_tree.get_children())
                for i, val in enumerate(cpu_vals):
                    label = ["user","nice","system","idle","iowait","irq","softirq","steal"][i]
                    restante = total_cpu - val
                    self.sistema_tree.insert("", "end", values=(label, val, restante))
                self.sistema_tree.insert("", "end", values=("Memória total", sistema['mem_tot_str'], ""))

                # coleta e atualiza dados de RAM
                # aqui você já calculou cpu_val e/ou uso_cpu
# escolha qual quer plotar: cpu_val (jiffies) ou uso_cpu (%)
                valor = cpu_hist      # ou valor = cpu_val, se preferir jiffies
                self.cpu_data.insert(0, valor)
                self.cpu_data = self.cpu_data[:50]

                self.line.set_ydata(self.cpu_data)
                # CPU em % — mantenha os eixos fixos de 0 a 100
                self.ax.set_ylim(0, 10)
                self.canvas.draw()

                self.ax.set_ylim(0, max(self.cpu_data) * 1.1)
                self.canvas.draw()

        except queue.Empty:
            pass
        self.root.after(500, self.update_interface)



    def on_close(self):
        self.coletor.stop()
        self.coletor.join(timeout=1.0)
        self.root.destroy()



if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardApp(root)
    root.mainloop()
