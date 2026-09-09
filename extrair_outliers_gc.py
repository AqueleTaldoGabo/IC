from Bio import SeqIO

INPUT_FASTA = "ITS2_Atlantic_Forest_tax.fasta"
OUTPUT_FASTA = "outliers_alto_gc.fasta"

dados = []

# Lógica de leitura e cálculo do %GC
for record in SeqIO.parse(INPUT_FASTA, "fasta"):
    seq_str = str(record.seq).upper()
    if len(seq_str) > 0:
        gc_perc = (
            (seq_str.count("G") + seq_str.count("C")) / len(seq_str)
        ) * 100
        dados.append((record, gc_perc))

# Ordena do maior %GC para o menor e pega as 2 primeiras
dados_ordenados = sorted(dados, key=lambda x: x[1], reverse=True)
outliers_gc = dados_ordenados[:2]

# Salva as 2 sequências em um novo arquivo FASTA
seqs_para_salvar = [item[0] for item in outliers_gc]
SeqIO.write(seqs_para_salvar, OUTPUT_FASTA, "fasta")

# Exibe as informações no terminal
print("=" * 60)
print("  OUTLIERS COM MAIOR %GC ENCONTRADOS ")
print("=" * 60)
for rec, gc in outliers_gc:
    print(f"ID: {rec.id}")
    print(f"  └─ %GC: {gc:.2f}% | Tamanho: {len(rec.seq)} pb\n")

print(f" Novo arquivo FASTA gerado com sucesso: '{OUTPUT_FASTA}'")
print("=" * 60)