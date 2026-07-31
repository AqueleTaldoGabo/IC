from Bio import Entrez, SeqIO
from ete3 import NCBITaxa
from tqdm import tqdm
from datetime import datetime
import os
import time
import pandas as pd

carregar_data()
#Aqui estão as informações necessárias do pandas e do Bio
usecols = ["specie","synonym"]
df = pd.read_csv("aceitos_e_sinonimos_final.csv", sep=";", usecols=usecols)
ncbi = NCBITaxa()
Entrez.email = "57024740015@unicentro.edu.br"
Entrez.api_key = "ee0f706baf098ef31b0c939dbb92e2319a08"
#A lista dos nomes das espécies, sendo separada pelos nomes aceitos e sinonimos
listaNomeOficial = df["specie"].unique()
listaNomeSinonimo = df["synonym"].unique()

print(ncbi.translate_to_names([9808, 9807]))
#Termo que vai definir o gene da pesquisa (Pelo menos uma dessas tem que ter um # em seu inicio)

search_term = f'((ITS2[Gene] OR "internal transcribed spacer 2"[All Fields]) and 200:5000[Sequence Length]) and ("{dataApartir}"[CDAT] : "3000"[CDAT])'
#search_term = f'((matK[Gene] OR "maturase K"[All Fields]) AND 200:5000[Sequence Length])'

arquivo_data = "ultimas_pesquisa.txt"

dataApartir = 
#A coletanea de todos ids
all_ids = []
tax_ids = []
metadata = []
a = list()
print()
nomes = list(listaNomeOficial)
#Percorre a lista dos nomes oficiais e armazena seus id (também está printando a espécie atual
#e a quantidade de blasts que ela tem)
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
            handle = Entrez.esearch(db="nucleotide", term=term_sin, retmax=100)
            record_sin = Entrez.read(handle)
            handle.close()
            print(record_sin["Count"])
            ids_sin = record_sin["IdList"]
            all_ids.extend(ids_sin)
            all_ids = sorted(set(all_ids))

            if ids_sin:
                handle = Entrez.esummary(db="nucleotide", id=",".join(ids_sin))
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
            time.sleep(0.1)

            
        time.sleep(0.1)
        nomes.pop(0)
        os.system('clear') or None

    except KeyboardInterrupt:
        break
    except:
        barrap.update(-1)
        os.system('clear') or None
        print("explodiu")


print("oiii")
handle = Entrez.efetch(db="nucleotide", id=all_ids, rettype="fasta", retmode="text")
sequences = list(SeqIO.parse(handle, "fasta"))
handle.close()

#Aqui escreve no .fasta
with open("ITS2_Atlantic_Forest.fasta", "w") as out:
    SeqIO.write(sequences, out, "fasta")


lineages = ncbi.get_lineage_translator(tax_ids)
names = ncbi.get_taxid_translator(tax_ids)

ranks_desejados = ["kingdom", "phylum", "class", "order", "family", "genus", "species"]

rank_map_total = {}

for taxid in tax_ids:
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

with open("ITS2_Atlantic_Forest_tax.fasta", "w") as out:
    for seq, taxid in zip(sequences, tax_ids):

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

salvar_data()
#filtro matk 297 - 5000
#filtro its2 200 - 5000
#ete2 <- procura

def carregar_data():
    if os.path.exists(arquivo_data):
        with open(arquivo_data, "r") as f:
            return f.read().strip()
    else:
        # Primeira execução
        return "1982/01/01"

def salvar_data():
    agora = datetime.now().strftime("%Y/%m/%d")
    with open(arquivo_data, "w") as f:
        f.write(agora)

