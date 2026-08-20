import tkinter as tk
from tkinter import ttk, filedialog
import threading
from BuscaTeste import executa_pipeline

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


def escrever_log(texto):

    log.insert(tk.END, texto + "\n")
    log.see(tk.END)

def iniciar():

    thread = threading.Thread(
        target=executa_pipeline
    )

    thread.start()

    data = entrada_data.get()
    arquivo = entrada_csv.get()
    tipo_marcador = marcador.get()

    print("Iniciando pesquisa")
    print("Data:", data)
    print("CSV:", arquivo)
    print("Marcador:", tipo_marcador)

janela = tk.Tk()
janela.title("Pipeline NCBI")
janela.geometry("600x500")

ttk.Label(
    janela,
    text="Pesquisa de Sequências",
    font=("Arial", 20)
).pack(pady=20)

#Data
ttk.Label(
    janela,
    text="Data inicial:"
).pack()

entrada_data = ttk.Entry(janela)
entrada_data.pack(pady=5)

entrada_data.insert(0, "18/08/2026")

#CSV
ttk.Label(
    janela,
    text="Arquivo de espécies:"
).pack(pady=(20, 5))

entrada_csv = ttk.Entry(
    janela,
    width=50
)

entrada_csv.pack()

ttk.Button(
    janela,
    text="Selecionar CSV",
    command=selecionar_csv
).pack(pady=5)

#Marcador
ttk.Label(
    janela,
    text="Marcador:"
).pack(pady=(20, 5))

marcador = ttk.Combobox(
    janela,
    values=["ITS2", "matK"],
    state="readonly"
)

marcador.set("ITS2")
marcador.pack()

#Iniciar
ttk.Button(
    janela,
    text="INICIAR PESQUISA",
    command=iniciar
).pack(pady=30)

#Log
log = tk.Text(
    janela,
    height=10,
    width=70
).pack(pady=10)

#Barra de progresso
progresso = ttk.Progressbar(
    janela,
    orient="horizontal",
    length=400,
    mode="determinate"
).pack(pady=10)

janela.mainloop()