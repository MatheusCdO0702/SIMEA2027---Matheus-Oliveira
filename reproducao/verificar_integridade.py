"""Confere arquivos preservados sem importar ou executar o simulador."""
from pathlib import Path
import hashlib, json
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'reproducao/SHA256.json').read_text(encoding='utf-8'))
errors=[]
for rel,expected in manifest.items():
    path=root/rel
    if not path.is_file():errors.append(f'AUSENTE: {rel}')
    elif hashlib.sha256(path.read_bytes()).hexdigest()!=expected:errors.append(f'DIFERENTE: {rel}')
print(f'Arquivos conferidos: {len(manifest)}; divergências: {len(errors)}')
for e in errors:print(e)
raise SystemExit(1 if errors else 0)
