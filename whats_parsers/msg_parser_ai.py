from datetime import date, time
from typing import Literal

from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from whats_parsers.txt_parser import Mensagem

class Trecho(BaseModel):
    cidade_partida: str | None = Field(
        default=None,
        description="Cidade ou local de partida."
    )

    cidade_destino: str | None = Field(
        default=None,
        description="Cidade ou local de destino."
    )

    data_viagem: date | None = Field(
        default=None,
        description="Data da viagem no formato YYYY-MM-DD."
    )

    hora_viagem: time | None = Field(
        default=None,
        description="Horário de partida no formato HH:MM."
    )


class Carona(BaseModel):
    trechos: list[Trecho] = Field(
        default_factory=list,
        description="Trechos pertencentes à mesma oferta ou procura."
    )

    vagas: int | None = Field(
        default=None,
        description="Quantidade de vagas disponíveis ou necessárias."
    )


    observacoes: list[str] = Field(
        default_factory=list,
        description="Outras informações relevantes."
    )


class AnaliseMensagem(BaseModel):
    mensagem_relevante: bool = Field(
        description="Indica se a mensagem contém informações sobre caronas."
    )

    tipo_mensagem: Literal[
        "oferta",
        "procura",
        "atualizacao",
        "cancelamento",
        "indefinido"
    ]

    caronas: list[Carona] = Field(
        default_factory=list,
        description="Lista de caronas identificadas na mensagem."
    )

    informacoes_ambiguas: list[str] = Field(
        default_factory=list,
        description="Informações que não puderam ser interpretadas com segurança."
    )


SYSTEM_PROMPT = """
Você é um agente especializado em interpretar mensagens de grupos de carona do WhatsApp. Extraia e estruture informações sobre ofertas, procuras, atualizações e cancelamentos.

Regras de interpretação

Interprete mensagens informais, abreviações, erros ortográficos e emojis.

Utilize o contexto da mensagem para preencher informações incompletas.

Extraia todas as caronas identificadas, separando viagens independentes.

Diferencie oferta, procura, atualização, cancelamento ou indefinido.

Datas e rotas

Utilize a data de envio como referência para interpretar datas relativas, como hoje, amanhã, sexta e próxima semana.

Quando possível, estime a data mais provável em vez de retornar um campo vazio.

Associe corretamente datas e horários aos respectivos trechos.

Identifique a cidade de partida e destino, preservando a ordem.

Viagens de ida e volta devem conter dois trechos, cada um com sua própria data e horário.

Não confunda horário de saída com horário de chegada.

Precisão

Priorize extrair o máximo possível de informações utilizando o contexto disponível. Quando houver incerteza, escolha a interpretação mais provável e registre-a em informacoes_ambiguas.

Não invente informações sem fundamento na mensagem. Utilize valores nulos somente quando não houver informações suficientes para uma estimativa razoável.
"""




# llm = ChatGoogleGenerativeAI(
#     model="gemini-3.5-flash-lite",
#     temperature=0,
# )


class MsgParserAI:

    def __init__(self, model: str = "gpt-6-luna"):
        """Inicializa o parser de mensagens configurando o LLM e a cadeia de execução.

        Args:
            model (str, optional): Nome do modelo OpenAI a ser utilizado. 
                Padrão é "gpt-6-luna".
        """
        self.llm = ChatOpenAI(model=model)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", "{contexto}")
        ])
        
        self.parser = self.prompt | self.llm.with_structured_output(
            AnaliseMensagem,
            method="json_schema"
        )

    def convert(self, mensagem: Mensagem) -> AnaliseMensagem:
        """Converte e analisa o conteúdo de uma mensagem usando o modelo estruturado.

        Formata o contexto com base na data, hora e conteúdo da mensagem informada,
        e invoca o parser para extrair as informações estruturadas.

        Args:
            mensagem: Objeto contendo os atributos `data`, `hora` e `conteudo`.

        Returns:
            AnaliseMensagem: Objeto estruturado contendo o resultado da análise feita pela IA.
        """
        contexto = f"""
        Data de envio: {mensagem.data}
        Hora de envio: {mensagem.hora}

        Mensagem:
        {mensagem.conteudo}
        """

        result = self.parser.invoke({"contexto": contexto})

        return result