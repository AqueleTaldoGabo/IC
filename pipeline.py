from Bio import Entrez, SeqIO
from ete3 import NCBITaxa
from datetime import datetime
import os
import time
import pandas as pd


def carregar_data(arquivo_data):
    if os.path.exists(arquivo_data):
        with open(arquivo_data, "r") as f:
            return f.read().strip()
    else:
        return "1982/01/01"


def salvar_data(arquivo_data):
    agora = datetime.now().strftime("%Y/%m/%d")
    with open(arquivo_data, "w") as f:
        f.write(agora)


def executa_pipeline(caminho_csv, data_inicial, marcador, callback_progresso=None, callback_log=None):
    arquivo_data = "ultimas_pesquisa.txt"
    dataApartir = data_inicial if data_inicial else carregar_data(arquivo_data)
    modo_escrita = "a" if os.path.exists(arquivo_data) else "w"

    usecols = ["specie", "synonym"]
    df = pd.read_csv(caminho_csv, sep=";", usecols=usecols)
    ncbi = NCBITaxa()
    Entrez.email = "57024740015@unicentro.edu.br"
    Entrez.api_key = "ee0f706baf098ef31b0c939dbb92e2319a08"

    listaNomeOficial = df["specie"].unique()

    if marcador == "ITS2":
        search_term = f'(ITS2[Gene] OR "internal transcribed spacer 2"[All Fields]) AND 200:5000[Sequence Length] AND {dataApartir}[PDAT]:3000/12/31[PDAT]'
    else:
        search_term = f'((matK[Gene] OR "maturase K"[All Fields]) AND 200:5000[Sequence Length] AND {dataApartir}[PDAT]:3000/12/31[PDAT])'

    print(f"Iniciando busca a partir da data: {dataApartir}")

    all_ids = []
    tax_ids = []
    metadata = []
    nomes = list(listaNomeOficial)

    total_especies = len(nomes)
    processados = 0
    total_sequencias_acumuladas = 0

    while nomes:
        try:
            nome = nomes[0]
            processados += 1

            term = f'({search_term}) AND "{nome}"[Organism]'

            handle = Entrez.esearch(db="nucleotide", term=term, retmax=300)
            record = Entrez.read(handle)
            handle.close()

            qtd_seqs = int(record["Count"])

            ids = record["IdList"]
            duplicadas = len(set(ids) & set(all_ids))

            all_ids.extend(ids)

            total_sequencias_acumuladas = len(set(all_ids))

            if callback_progresso:
                callback_progresso(processados, total_especies, total_sequencias_acumuladas)

            if callback_log:
                if qtd_seqs > 0:
                    if duplicadas > 0:
                        callback_log(
                            f"[{processados}/{total_especies}] {nome} - "
                            f"Encontradas {qtd_seqs} sequência(s) - "
                            f"{duplicadas} DUPLICADA(S)",
                            tag="amarelo"
                        )
                    else:
                        callback_log(
                            f"[{processados}/{total_especies}] {nome} - "
                            f"Encontradas {qtd_seqs} sequência(s)",
                            tag="verde"
                        )
                else:
                    callback_log(
                        f"[{processados}/{total_especies}] {nome} - "
                        f"Nenhuma sequência encontrada",
                        tag="vermelho"
                    )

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
                handle = Entrez.esearch(db="nucleotide", term=term_sin, retmax=300)
                record_sin = Entrez.read(handle)
                handle.close()

                qtd_sin = int(record_sin["Count"])

                ids_sin = record_sin["IdList"]
                duplicadas = len(set(ids_sin) & set(all_ids))

                all_ids.extend(ids_sin)

                total_sequencias_acumuladas = len(set(all_ids))

                if callback_progresso:
                    callback_progresso(processados, total_especies, total_sequencias_acumuladas)

                if callback_log:
                    if qtd_sin > 0:
                        if duplicadas > 0:
                            callback_log(
                                f"  |- Sinônimo: {sinonimo} - "
                                f"Encontradas {qtd_sin} sequência(s) - "
                                f"{duplicadas} DUPLICADA(S)",
                                tag="amarelo"
                            )
                        else:
                            callback_log(
                                f"  |- Sinônimo: {sinonimo} - "
                                f"Encontradas {qtd_sin} sequência(s)",
                                tag="verde"
                            )
                    else:
                        callback_log(
                            f"  |- Sinônimo: {sinonimo} - "
                            f"Nenhuma sequência encontrada",
                            tag="vermelho"
                        )

                time.sleep(0.1)

            time.sleep(0.1)
            nomes.pop(0)

        except KeyboardInterrupt:
            break
        except Exception as e:
            processados -= 1
            if callback_log:
                callback_log(f"Erro no processamento de {nome}: {e}", tag="vermelho")
            time.sleep(2)

    ids_unicos = list(dict.fromkeys(all_ids))
    duplicadas_removidas = len(all_ids) - len(ids_unicos)

    if callback_log:
        callback_log(f"\nBuscas encerradas.", tag="normal")
        callback_log(f"Total bruto de IDs: {len(all_ids)}", tag="normal")
        callback_log(f"IDs duplicados removidos: {duplicadas_removidas}", tag="verde" if duplicadas_removidas > 0 else "normal")
        callback_log(f"Total líquido a baixar: {len(ids_unicos)}", tag="verde")

    if callback_progresso:
        callback_progresso(total_especies, total_especies, len(ids_unicos))

    batch_summary = 200
    for i in range(0, len(ids_unicos), batch_summary):
        lote_ids = ids_unicos[i:i + batch_summary]
        try:
            handle = Entrez.esummary(db="nucleotide", id=",".join(lote_ids))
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
        except Exception as e:
            if callback_log:
                callback_log(f"Erro ao buscar metadados do lote: {e}", tag="vermelho")

    sequences = []
    batch_size = 50
    for i in range(0, len(ids_unicos), batch_size):
        lote = ids_unicos[i:i + batch_size]
        for tentativa in range(3):
            try:
                handle = Entrez.efetch(db="nucleotide", id=lote, rettype="fasta", retmode="text")
                sequences.extend(list(SeqIO.parse(handle, "fasta")))
                handle.close()
                break
            except Exception:
                time.sleep(2)

    nome_fasta = f"{marcador}_Atlantic_Forest.fasta"
    with open(nome_fasta, modo_escrita) as out:
        SeqIO.write(sequences, out, "fasta")

    ranks_desejados = ["kingdom", "phylum", "class", "order", "family", "genus", "species"]
    rank_map_total = {}

    for taxid in tax_ids:
        try:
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
        except ValueError:
            rank_map_total[taxid] = {}

    nome_tax_fasta = f"{marcador}_Atlantic_Forest_tax.fasta"
    with open(nome_tax_fasta, modo_escrita) as out:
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

    salvar_data(arquivo_data)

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
            if callback_log:
                callback_log("Planilha relatorio_sequencias.xlsx gerada com sucesso!", tag="verde")
        except Exception as e:
            if callback_log:
                callback_log(f"Erro ao salvar arquivo Excel: {e}", tag="vermelho")