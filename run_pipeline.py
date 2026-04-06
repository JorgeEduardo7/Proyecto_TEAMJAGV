"""
============================================================
EJECUTAR PIPELINE COMPLETO
BI Educación Bolivia | Instituto Técnico Superior
============================================================
Este script ejecuta todo el pipeline en orden:
  1. Bronze (Ingesta)
  2. Silver (Limpieza)
  3. Gold   (Modelado + KPIs)
  4. Abre el Dashboard (Streamlit)

Uso:
  python run_pipeline.py           # Solo pipeline
  python run_pipeline.py --dash    # Pipeline + abrir dashboard
============================================================
"""

import subprocess
import sys
import os

BASE = os.path.dirname(os.path.abspath(__file__))

def run(script: str, nombre: str):
    print(f"\n{'='*55}")
    print(f"  ▶ Ejecutando: {nombre}")
    print(f"{'='*55}")
    result = subprocess.run([sys.executable, script], cwd=BASE)
    if result.returncode != 0:
        print(f"\n❌ Error en {nombre}. Revisa los logs en data/*/")
        sys.exit(1)
    print(f"  ✅ {nombre} completado.\n")


if __name__ == '__main__':
    print("\n" + "🚀 " * 20)
    print("  PIPELINE COMPLETO — BI EDUCACIÓN BOLIVIA")
    print("🚀 " * 20)

    run(os.path.join(BASE, 'bronze', 'bronze_ingesta.py'),         'CAPA BRONZE — Ingesta')
    run(os.path.join(BASE, 'silver', 'silver_transformacion.py'),  'CAPA SILVER — Limpieza')
    run(os.path.join(BASE, 'gold',   'gold_modelado.py'),          'CAPA GOLD   — Modelado y KPIs')

    print("\n" + "✅ " * 20)
    print("  PIPELINE COMPLETADO EXITOSAMENTE")
    print("✅ " * 20)

    if '--dash' in sys.argv:
        print("\n  🌐 Abriendo Dashboard en http://localhost:8501 ...")
        subprocess.run([sys.executable, '-m', 'streamlit', 'run',
                        os.path.join(BASE, 'dashboard', 'app.py')])
    else:
        print("\n  Para abrir el dashboard:")
        print("  streamlit run dashboard/app.py")
        print("\n  O ejecuta todo junto:")
        print("  python run_pipeline.py --dash\n")
