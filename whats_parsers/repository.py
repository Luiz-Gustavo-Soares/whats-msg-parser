import json

from whats_parsers.database import conectar
from whats_parsers.utils import gerar_hash_mensagem


def verificar_mensagem_processada(metadados: dict, whatsapp_hash=None):
    '''Verifica se uma mensagem já foi processada do banco de dados'''
    with conectar() as conn:
        whatsapp_hash =  whatsapp_hash if whatsapp_hash is not None else gerar_hash_mensagem(metadados["grupo_name"], metadados["remetente"], metadados["mensagem"])

        existente = conn.execute(
            """
            SELECT id FROM mensagens
            WHERE whatsapp_message_hash = ?
            """,
            (whatsapp_hash,)
        ).fetchone()

        return existente


def salvar_resultado(resultado, metadados: dict):
    with conectar() as conn:

        whatsapp_hash = gerar_hash_mensagem(metadados["grupo_name"], metadados["remetente"], metadados["mensagem"])

   
        if verificar_mensagem_processada(metadados, whatsapp_hash):
            return

        cursor = conn.execute(
            """
            INSERT INTO mensagens (
                whatsapp_message_hash,
                grupo_name,
                remetente,
                data_envio,
                hora_envio,
                conteudo_original,
                mensagem_relevante,
                tipo_mensagem,
                informacoes_ambiguas
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                whatsapp_hash,
                metadados.get("grupo_name"),
                metadados.get("remetente"),
                metadados["data"],
                metadados["hora"],
                metadados["mensagem"],
                int(resultado.mensagem_relevante),
                resultado.tipo_mensagem,
                json.dumps(
                    resultado.informacoes_ambiguas,
                    ensure_ascii=False
                )
            )
        )

        mensagem_id = cursor.lastrowid

        # Salva as caronas identificadas.
        for numero, carona in enumerate(resultado.caronas, start=1):

            cursor = conn.execute(
                """
                INSERT INTO caronas (
                    mensagem_id,
                    numero,
                    vagas,
                    observacoes
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    mensagem_id,
                    numero,
                    carona.vagas,
                    json.dumps(
                        carona.observacoes,
                        ensure_ascii=False
                    )
                )
            )

            carona_id = cursor.lastrowid

            # Salva os trechos da carona.
            for ordem, trecho in enumerate(carona.trechos, start=1):
                conn.execute(
                    """
                    INSERT INTO trechos (
                        carona_id,
                        ordem,
                        cidade_partida,
                        cidade_destino,
                        data_viagem,
                        hora_viagem
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        carona_id,
                        ordem,
                        trecho.cidade_partida,
                        trecho.cidade_destino,
                        trecho.data_viagem.isoformat()
                            if trecho.data_viagem else None,
                        trecho.hora_viagem.strftime("%H:%M")
                            if trecho.hora_viagem else None
                    )
                )

        return mensagem_id
