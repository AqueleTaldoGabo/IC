from Bio import Entrez, SeqIO
from ete3 import NCBITaxa
from tqdm import tqdm
from datetime import datetime
import os
import time
import pandas as pd

def executa_pipeline(data, arquivo, tipo_marcador):

<<<<<<< Updated upstream
def carregar_data(arquivo_data):
    if os.path.exists(arquivo_data):
        with open(arquivo_data, "r") as f:
            return f.read().strip()
    else:
        # Primeira execução
        return "1982/01/01"

def salvar_data(arquivo_data):
    agora = datetime.now().strftime("%Y/%m/%d")
    with open(arquivo_data, "w") as f:
        f.write(agora)

arquivo_data = "ultimas_pesquisa.txt"
dataApartir = carregar_data(arquivo_data)
modo_escrita = "a" if os.path.exists(arquivo_data) else "w"

#Aqui estão as informações necessárias do pandas e do Bio
usecols = ["specie","synonym"]
df = pd.read_csv("aceitos_e_sinonimos_final.csv", sep=";", usecols=usecols)
ncbi = NCBITaxa()
Entrez.email = "57024740015@unicentro.edu.br"
Entrez.api_key = "ee0f706baf098ef31b0c939dbb92e2319a08"

#A lista dos nomes das espécies, sendo separada pelos nomes aceitos e sinonimos
listaNomeOficial = df["specie"].unique()
listaNomeSinonimo = df["synonym"].unique()

#Termo que vai definir o gene da pesquisa (Pelo menos uma dessas tem que ter um # em seu inicio)
search_term = f'(ITS2[Gene] OR "internal transcribed spacer 2"[All Fields]) AND 200:5000[Sequence Length] AND {dataApartir}[PDAT]:3000/12/31[PDAT]'
#search_term = f'((matK[Gene] OR "maturase K"[All Fields]) AND 200:5000[Sequence Length] AND {dataApartir}[PDAT]:3000/12/31[PDAT])'
print(f"Iniciando busca a partir da data: {dataApartir}")
#A coletanea de todos ids
all_ids = []
tax_ids = []
metadata = []
a = list()
print()
nomes = list(listaNomeOficial)

barrap = tqdm(total=len(nomes))
while nomes:
    try:
        barrap.update(1)
        nome = nomes[0]
        print(nome)
        term = f'({search_term}) AND "{nome}"[Organism]'

        handle = Entrez.esearch(db="nucleotide", term=term, retmax=300)
        record = Entrez.read(handle)
        handle.close()
        print(record["Count"])
        if record["Count"] != "0":
            print("Okay")
        else:
            print("Deu errado")
        ids = record["IdList"]
        all_ids.extend(ids)
        
        if ids: 
            all_ids = sorted(set(all_ids))
            handle = Entrez.esummary(db="nucleotide", id=",".join(ids))
            summaries = Entrez.read(handle) 
            handle.close() 
            for item in summaries: 
                tax_ids.append(int(item["TaxId"]))
                metadata.append({
                    "accession": item["Caption"],
                    "taxid": int(item["TaxId"]),
                    "create_date": item.get("CreateDate", ""),
                    "update_date": item.get("UpdateDate", ""),
                    "title": item.get("Title", "")
                    })
        sinonimos = (
            df[df['specie'] == nome]['synonym']
            .dropna()
            .astype(str)
            .str.strip()
            .unique()
        )

        sinonimos = [s for s in sinonimos if s and s != nome]

        for sinonimo in sinonimos:
            term_sin = f'({search_term}) AND "{sinonimo}"[Organism]'
            print(sinonimo)
            handle = Entrez.esearch(db="nucleotide", term=term_sin, retmax=300)
            record_sin = Entrez.read(handle)
            handle.close()
            print(record_sin["Count"])
            ids_sin = record_sin["IdList"]
            all_ids.extend(ids_sin)
            all_ids = sorted(set(all_ids))
=======
    #A
    #Aqui estão as informações necessárias do pandas e do Bio
    usecols = ["specie","synonym"]
    df = pd.read_csv("aceitos_e_sinonimos_editado.csv", sep=";", usecols=usecols)
    ncbi = NCBITaxa()
    Entrez.email = "57024740015@unicentro.edu.br"
    Entrez.api_key = "ee0f706baf098ef31b0c939dbb92e2319a08"
    #A lista dos nomes das espécies, sendo separada pelos nomes aceitos e sinonimos
    listaNomeOficial = df["specie"].unique()
    listaNomeSinonimo = df["synonym"].unique()

    print(ncbi.translate_to_names([9808, 9807]))
    #Termo que vai definir o gene da pesquisa (Pelo menos uma dessas tem que ter um # em seu inicio)

    #search_term = f'(ITS2[Gene] OR "internal transcribed spacer 2"[All Fields])'
    search_term = f'(matK[Gene] OR "maturase K"[All Fields] and 300:5000[Sequence Length])'

    #A coletanea de todos ids
    all_ids = []
    tax_ids = []
    metadata = []
    a = list()

    nomes = list(listaNomeOficial)
    #Percorre a lista dos nomes oficiais e armazena seus id (também está printando a espécie atual
    #                                                        e a quantidade de blasts que ela tem)
    barrap = tqdm(nomes)
    while nomes:
        try:
            barrap.update(1)
            nome = nomes[0]
            print(nome)
            term = f'({search_term}) AND {nome}[Organism]'

            handle = Entrez.esearch(db="nucleotide", term=term, retmax=100)
            record = Entrez.read(handle)
            handle.close()
            print(record["Count"])
            if record["Count"] != "0":
                print("Okay")
            else:
                print("Deu errado")
            ids = record["IdList"]
            all_ids.extend(ids)
            
            if ids: 
                handle = Entrez.esummary(db="nucleotide", id=",".join(ids))
                summaries = Entrez.read(handle) 
                handle.close() 
                for item in summaries: 
                    tax_ids.append(int(item["TaxId"]))
                    metadata.append({
                        "accession": item["Caption"],
                        "taxid": int(item["TaxId"]),
                        "create_date": item.get("CreateDate", ""),
                        "update_date": item.get("UpdateDate", ""),
                        "title": item.get("Title", "")
                        })
            sinonimos = df[df["specie"] == nome]["synonym"].dropna().unique()
>>>>>>> Stashed changes

            for sinonimo in sinonimos:
                term_sin = f'({search_term}) AND "{sinonimo}"[Organism]'
                print(sinonimo)
                handle = Entrez.esearch(db="nucleotide", term=term_sin, retmax=100)
                record_sin = Entrez.read(handle)
                handle.close()
                print(record_sin["Count"])
                ids_sin = record_sin["IdList"]
                all_ids.extend(ids_sin)

<<<<<<< Updated upstream
=======
                if ids_sin:
                    handle = Entrez.esummary(db="nucleotide", id=",".join(ids_sin))
                    summaries = Entrez.read(handle)
                    handle.close()

>>>>>>> Stashed changes
                for item in summaries:
                    tax_ids.append(int(item["TaxId"]))
                    metadata.append({
                        "accession": item["Caption"],
                        "taxid": int(item["TaxId"]),
                        "create_date": item.get("CreateDate", ""),
                        "update_date": item.get("UpdateDate", ""),
                        "title": item.get("Title", "")
<<<<<<< Updated upstream
                    })
            time.sleep(0.1)

            
        time.sleep(0.1)
        nomes.pop(0)
        os.system('clear') or None

    except KeyboardInterrupt:
        break
    except Exception as e:
        barrap.update(-1)
        os.system('clear') or None
        print("explodiu")
        time.sleep(2)
=======
                        })

                time.sleep(0.1)
                

            time.sleep(0.1)
            nomes.pop(0)
            os.system('clear') or None
        except:
            barrap.update(-1)
            os.system('clear') or None
            print("explodiu")
>>>>>>> Stashed changes


print("oiii")

<<<<<<< Updated upstream
sequences = []
batch_size = 50
for i in range(0, len(all_ids), batch_size):
    lote = all_ids[i:i + batch_size]
    for tentativa in range(3):
        try:
            handle = Entrez.efetch(db="nucleotide", id=lote, rettype="fasta", retmode="text")
            sequences.extend(list(SeqIO.parse(handle, "fasta")))
            handle.close()
            break
        except Exception:
            time.sleep(2)

with open("ITS2_Atlantic_Forest.fasta", modo_escrita) as out:
    SeqIO.write(sequences, out, "fasta")
=======
    handle = Entrez.efetch(db="nucleotide", id=all_ids, rettype="fasta", retmode="text")
    sequences = list(SeqIO.parse(handle, "fasta"))
    handle.close()

    #Aqui escreve no .fasta
    with open("matK_Atlantic_Forest.fasta", "w") as out:
        SeqIO.write(sequences, out, "fasta")
>>>>>>> Stashed changes


    lineages = ncbi.get_lineage_translator(tax_ids)
    names = ncbi.get_taxid_translator(tax_ids)

    ranks_desejados = ["kingdom", "phylum", "class", "order", "family", "genus", "species"]

    rank_map_total = {}

<<<<<<< Updated upstream
for taxid in tax_ids:
    try:
=======
    for taxid in tax_ids:
>>>>>>> Stashed changes
        lineage = ncbi.get_lineage(taxid)
        ranks = ncbi.get_rank(lineage)
        names_lineage = ncbi.get_taxid_translator(lineage)

        rank_map = {}
        for lin_id in lineage:
            rank = ranks.get(lin_id)
            if rank in ranks_desejados:
                nome = names_lineage.get(lin_id, "")
                nome = nome.replace(" ", "_")
                rank_map[rank] = nome

        rank_map_total[taxid] = rank_map
<<<<<<< Updated upstream
    except ValueError:
        print(f"Aviso: TaxID {taxid} nao encontrado na base local do ETE3.")
        rank_map_total[taxid] = {}

with open("ITS2_Atlantic_Forest_tax.fasta", modo_escrita) as out:
    for seq, taxid in zip(sequences, tax_ids):
=======

    with open("matK_Atlantic_Forest_tax.fasta", "w") as out:
        for seq, taxid in zip(sequences, tax_ids):
>>>>>>> Stashed changes

            rank_map = rank_map_total.get(taxid, {})

            header = f">{seq.id};tax="
            header += f"k:{rank_map.get('kingdom','')},"
            header += f"p:{rank_map.get('phylum','')},"
            header += f"c:{rank_map.get('class','')},"
            header += f"o:{rank_map.get('order','')},"
            header += f"f:{rank_map.get('family','')},"
            header += f"g:{rank_map.get('genus','')},"
            header += f"s:{rank_map.get('species','')};\n"

            out.write(header)
            out.write(str(seq.seq) + "\n")

salvar_data(arquivo_data)

<<<<<<< Updated upstream

if metadata:
    df_meta = pd.DataFrame(metadata).drop_duplicates(subset=["accession"])

    df_meta["family"] = df_meta["taxid"].apply(
        lambda x: rank_map_total.get(x, {}).get("family", "Nao_Identificada")
    )
    df_meta["species"] = df_meta["taxid"].apply(
        lambda x: rank_map_total.get(x, {}).get("species", "Nao_Identificada")
    )
    df_meta["ano"] = pd.to_datetime(
        df_meta["create_date"], errors="coerce"
    ).dt.year

    resumo_familias = (
        df_meta.groupby("family")
        .agg(
            total_sequencias=("accession", "count"),
            qtd_especies=("species", lambda x: x[x != "Nao_Identificada"].nunique())
        )
        .reset_index()
        .sort_values(by="total_sequencias", ascending=False)
    )
    evolucao_ano = (
        df_meta.groupby("ano")
        .size()
        .reset_index(name="quantidade_sequencias")
        .sort_values(by="ano")
    )

    evolucao_familias_ano = pd.crosstab(df_meta["family"], df_meta["ano"])

    try:
        with pd.ExcelWriter("relatorio_sequencias.xlsx", engine="openpyxl") as writer:
            resumo_familias.to_excel(writer, sheet_name="Resumo_Familias", index=False)
            evolucao_ano.to_excel(writer, sheet_name="Evolucao_Geral_Ano", index=False)
            evolucao_familias_ano.to_excel(writer, sheet_name="Evolucao_Familias_Ano")
        print("Planilha relatorio_sequencias.xlsx gerada com sucesso!")
    except Exception as e:
        print(f"Erro ao salvar arquivo Excel: {e}")
=======
    #filtro matk 297 - 5000
    #filtro its2 200 - 5000
    #ete2 <- procura
>>>>>>> Stashed changes
