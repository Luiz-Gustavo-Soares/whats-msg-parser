from dataclasses import dataclass
from typing import List
from pathlib import Path


@dataclass
class Mensagem:
    grupo_name: str
    data: str
    hora: str
    remetente: str
    conteudo: str
    mensagem: str

    def is_valid(self):
        '''Verifica se a mensagem é valida'''
        return len(self.conteudo) >= 20


def txt_to_object_msg_parser(path: Path) -> List[Mensagem]:
    """Analisa um arquivo de texto de conversa e o converte em uma lista de objetos Mensagem.

    A função lê o arquivo linha por linha, extraindo data, hora, remetente e conteúdo
    da mensagem. Linhas que continuam a mensagem anterior (quebras de linha no corpo
    da mensagem) são anexadas à mensagem anterior.

    Args:
        path (Path): O caminho para o arquivo de texto contendo a conversa.

    Returns:
        List[Mensagem]: Uma lista de objetos `Mensagem` extraídos do arquivo.

    Raises:
        FileNotFoundError: Se o arquivo especificado em `path` não existir.
    """

    mensagens: List[Mensagem] = []

    with open(path, 'r') as conversa:
        for line in conversa:
            line_strip = line.strip()
            try:
                msg = line_strip
                data, msg = msg.split(' ', 1)
                hora, msg = msg.split(' - ', 1)
            except ValueError as e:
                mensagens[-1].conteudo += line
                mensagens[-1].mensagem += line
                continue

            try:
                remetente, msg = msg.split(': ', 1)
            except ValueError as e:
                continue


            mensagens.append(Mensagem(path.name.split('.', 1)[0], data, hora, remetente, msg, line_strip))

    return mensagens
