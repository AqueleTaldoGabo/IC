import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pipeline import executa_pipeline, carregar_data


class RedirecionadorTexto:
    def __init__(self, widget_texto):
        self.widget_texto = widget_texto

    def write(self, texto):
        if texto:
            self.widget_texto.insert(tk.END, texto)
            self.widget_texto.see(tk.END)

    def flush(self):
        pass


def selecionar_csv():
    arquivo = filedialog.askopenfilename(
        title="Selecionar arquivo CSV",
        filetypes=[
            ("Arquivos CSV", "*.csv"),
            ("Todos os arquivos", "*.*")
        ]
    )
    if arquivo:
        entrada_csv.delete(0, tk.END)
        entrada_csv.insert(0, arquivo)


def escrever_log_com_cor(texto, tag="normal"):
    log.insert(tk.END, texto + "\n", tag)
    log.see(tk.END)


def atualizar_progresso(atual, total, sequencias_totais):
    porcentagem = (atual / total) * 100 if total > 0 else 0
    progresso['value'] = porcentagem
    lbl_progresso.config(
        text=f"Progresso: {atual}/{total} espécies ({porcentagem:.1f}%) | Sequências encontradas: {sequencias_totais}"
    )


def rodar_thread(caminho_csv, data, tipo_marcador):
    btn_iniciar.config(state="disabled")
    stdout_original = sys.stdout

    try:
        sys.stdout = RedirecionadorTexto(log)
        
        executa_pipeline(
            caminho_csv=caminho_csv,
            data_inicial=data,
            marcador=tipo_marcador,
            callback_progresso=atualizar_progresso,
            callback_log=escrever_log_com_cor
        )
        escrever_log_com_cor("\n=== Processamento finalizado! ===", tag="verde")
    except Exception as e:
        escrever_log_com_cor(f"\n[ERRO CRÍTICO]: {e}", tag="vermelho")
    finally:
        sys.stdout = stdout_original
        btn_iniciar.config(state="normal")


def iniciar():
    arquivo = entrada_csv.get().strip()
    data = entrada_data.get().strip()
    tipo_marcador = marcador.get()

    if not arquivo:
        messagebox.showwarning("Aviso", "Por favor, selecione um arquivo CSV!")
        return

    log.delete("1.0", tk.END)
    progresso['value'] = 0
    lbl_progresso.config(text="Progresso: 0/0 espécies (0%) | Sequências encontradas: 0")

    thread = threading.Thread(
        target=rodar_thread,
        args=(arquivo, data, tipo_marcador),
        daemon=True
    )
    thread.start()


# Configuração da Interface
janela = tk.Tk()
janela.title("Pipeline NCBI")
janela.geometry("600x680")

ttk.Label(
    janela,
    text="Pesquisa de Sequências",
    font=("Arial", 20)
).pack(pady=15)

# Data (carrega a última data gravada em ultimas_pesquisa.txt)
ttk.Label(janela, text="Data inicial:").pack()
entrada_data = ttk.Entry(janela)
entrada_data.pack(pady=5)
entrada_data.insert(0, carregar_data("ultimas_pesquisa.txt"))

# CSV
ttk.Label(janela, text="Arquivo de espécies:").pack(pady=(15, 5))
entrada_csv = ttk.Entry(janela, width=50)
entrada_csv.pack()

ttk.Button(
    janela,
    text="Selecionar CSV",
    command=selecionar_csv
).pack(pady=5)

# Marcador
ttk.Label(janela, text="Marcador:").pack(pady=(15, 5))
marcador = ttk.Combobox(
    janela,
    values=["ITS2", "matK"],
    state="readonly"
)
marcador.set("ITS2")
marcador.pack()

# Botão Iniciar
btn_iniciar = ttk.Button(
    janela,
    text="INICIAR PESQUISA",
    command=iniciar
)
btn_iniciar.pack(pady=20)

# Log com estilização de cores
log = tk.Text(janela, height=10, width=65)
log.tag_config("verde", foreground="#008000")
log.tag_config("vermelho", foreground="#D8000C")
log.tag_config("amarelo", foreground="#DAA520")
log.tag_config("normal", foreground="#000000")
log.pack(pady=5)

# Progresso com Texto + Barra
lbl_progresso = ttk.Label(janela, text="Progresso: 0/0 espécies (0%) | Sequências encontradas: 0")
lbl_progresso.pack(pady=(10, 2))

progresso = ttk.Progressbar(
    janela,
    orient="horizontal",
    length=450,
    mode="determinate"
)
progresso.pack(pady=5)

janela.mainloop()
