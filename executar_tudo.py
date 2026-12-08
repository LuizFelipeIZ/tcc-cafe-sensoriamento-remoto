"""
Roda, em ordem, todas as etapas que funcionam sem internet (2 a 5) e os
experimentos. A etapa 1 (coleta) precisa de internet e do Google Earth
Engine; os arquivos que ela gera já estão em dados/brutos/.

    python executar_tudo.py              # etapas 2 a 5 (~6 min)
    python executar_tudo.py --com-experimentos   # + experimentos (~6 min a mais)

No final, relatorio_metricas.py junta todas as métricas em
resultados/metricas_todas.csv e escreve resultados/RELATORIO_METRICAS.md com o
que mudou em relação ao último commit.
"""
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ETAPAS = [
    "etapa2_preprocessamento/2a_auditoria_e_matriz.py",
    "etapa2_preprocessamento/2b_calibracao_ndvi.py",
    "etapa3_base/3_montar_base.py",
    "etapa4_modelagem/4a_random_forest_kfold_aninhado.py",
    "etapa4_modelagem/4b_previsores_intrasafra.py",
    "etapa5_avaliacao/5a_importancia_mdi.py",
    "etapa5_avaliacao/5c_erros_e_diagnosticos.py",
    "etapa5_avaliacao/5d_figuras_metodologia.py",
    "etapa5_avaliacao/5e_numeros_do_texto.py",
    "etapa5_avaliacao/5f_cenarios.py",
    "etapa5_avaliacao/5g_series_por_cenario.py",
    "etapa5_avaliacao/5h_eventos_slides.py",
    "etapa5_avaliacao/5i_robustez.py",
]
EXPERIMENTOS = [
    "experimentos/e1_validacao_espacial_e_temporal.py",
    "experimentos/e2_kfold_por_safra.py",
    "experimentos/e3_residualizacao.py",
    "experimentos/e4_deficit_hidrico_no_modelo.py",
    "experimentos/e5_dano_shap_por_evento.py",
]

lista = ETAPAS + (EXPERIMENTOS if "--com-experimentos" in sys.argv else [])
for script in lista:
    print(f"\n{'=' * 78}\n>>> {script}\n{'=' * 78}", flush=True)
    t0 = time.time()
    subprocess.run([sys.executable, str(RAIZ / script)], check=True, cwd=RAIZ)
    print(f"[{time.time() - t0:.0f} s]")
# Relatório de todas as métricas e do que mudou desde o último commit
print(f"\n{'=' * 78}\n>>> relatorio_metricas.py\n{'=' * 78}", flush=True)
subprocess.run([sys.executable, str(RAIZ / "relatorio_metricas.py")], check=True, cwd=RAIZ)
print("\nPronto. Tabelas e números em resultados/, figuras em resultados/figuras/.")
print("Para revisar: resultados/RELATORIO_METRICAS.md (o que mudou e as tabelas principais).")
