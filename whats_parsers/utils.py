import hashlib
import json


def gerar_hash_mensagem(grupo_name: str, remetente: str, conteudo: str) -> str:
    dados = {
        "grupo_name": grupo_name,
        "remetente": remetente,
        "conteudo": conteudo
    }

    payload = json.dumps(
        dados,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()
