from whats_parsers.msg_parser_ai import MsgParserAI
from whats_parsers.txt_parser import txt_to_object_msg_parser
from whats_parsers.repository import salvar_resultado, verificar_mensagem_processada
from whats_parsers.database import criar_tabelas
from tqdm import tqdm
from pathlib import Path
from dotenv import load_dotenv
import logging


load_dotenv()

logger = logging.getLogger(__name__)

class WhatsAppProcessor:
    """Classe responsável por processar arquivos de conversas do WhatsApp
    utilizando IA e salvar os resultados estruturados.
    """

    def __init__(self, conversas_dir: str = "./conversas") -> None:
        """Inicializa o processador de conversas do WhatsApp.

        Args:
            conversas_dir (str, optional): Caminho para o diretório de conversas.
                Padrão é "./conversas".
        """

        criar_tabelas()
        self.conversas_dir = Path(conversas_dir)
        self.parserai = MsgParserAI()

    def process(self) -> None:
        """Executa o processamento de todos os arquivos .txt encontrados no diretório.

        Itera sobre cada arquivo de conversa, valida as mensagens, verifica se
        já foram processadas anteriormente, converte usando a IA e salva o resultado.
        """
        for item in self.conversas_dir.glob("*.txt"):
            for mensagem in tqdm(txt_to_object_msg_parser(item), desc=item.name):
                try:
                    meta = mensagem.__dict__

                    if not mensagem.is_valid():
                        continue

                    if verificar_mensagem_processada(meta):
                        continue

                    result = self.parserai.convert(mensagem)
                    
                    if result.mensagem_relevante:
                        salvar_resultado(result, meta)

                except Exception as e:
                    logger.error(f"Erro ao processar mensagem do remetente {mensagem.remetente}: {e}")
                except KeyboardInterrupt:
                    print('\n\nSaindo...')
                    exit()
