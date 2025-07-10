import ctypes
import tkinter as tk
from tkinter import ttk
import threading
import queue
import time

# === Structs (mantidas do seu código original) ===
class Sistema(ctypes.Structure):
    _fields_ = [
        ("cpu_global", ctypes.c_int * 8),
        ("cpu_s", (ctypes.c_int * 8) * 16),
        ("mem_tot", ctypes.c_char_p),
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

# === Sistema de Coleta com Thread ===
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
                    # parse vmrss to integer KB
                    vmrss_kb = 0
                    if proc.vmrss:
                        try:
                            vmrss_kb = int(decode(proc.vmrss).split()[0])
                        except:
                            vmrss_kb = 0
                    utime = proc.utime
                    stime = proc.stime
                    processos.append({
                        'PID': pid,
                        'nome': nome,
                        'status': status,
                        'user': user,
                        'thread_u': thread_u,
                        'kthread': kthread,
                        'vmrss_kb': vmrss_kb,
                        'utime': utime,
                        'stime': stime
                    })
                    p = proc.prox

                sistema_ptr = lib.armazena_globais()
                sistema_raw = sistema_ptr.contents
                sistema = {
                    'cpu_global': list(sistema_raw.cpu_global),
                    'mem_tot_str': decode(sistema_raw.mem_tot)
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
            "Memória RAM", "% de Memória", "Tempo de Processo", "Tempo de Sistema", "CPU"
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

                self.processos_tree.delete(*self.processos_tree.get_children())
                for p in processos:
                    mem_pct = p['vmrss_kb'] / mem_total_kb * 100 if mem_total_kb > 0 else 0
                    cpu_val = p['utime'] + p['stime']  # raw CPU time
                    self.processos_tree.insert("", "end", values=(
                        p['PID'], p['nome'], p['status'], p['user'], p['thread_u'], p['kthread'],
                        f"{p['vmrss_kb']} KB", f"{mem_pct:.2f}%", p['utime'], p['stime'], cpu_val
                    ))

                self.sistema_tree.delete(*self.sistema_tree.get_children())
                for i, val in enumerate(cpu_vals):
                    label = ["user","nice","system","idle","iowait","irq","softirq","steal"][i]
                    restante = total_cpu - val
                    self.sistema_tree.insert("", "end", values=(label, val, restante))
                self.sistema_tree.insert("", "end", values=("Memória total", sistema['mem_tot_str'], ""))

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
