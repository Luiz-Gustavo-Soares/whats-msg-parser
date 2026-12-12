# WhatsApp Parsers

Pacote Python desenvolvido para identificar e extrair informações sobre caronas em conversas exportadas do WhatsApp. A partir de arquivos `.txt`, o pacote utiliza IA para analisar as mensagens, reconhecer ofertas e pedidos de carona e extrair informações como cidades de origem e destino, datas, horários e quantidade de vagas. Os dados identificados são estruturados e armazenados em um banco de dados para possibilitar consultas e análises posteriores.

Atualmente, o processamento é realizado a partir de arquivos de conversa exportados do WhatsApp. O pacote não realiza a leitura direta de mensagens ou grupos dentro do aplicativo.

## Funcionalidades

- Leitura de arquivos `.txt` exportados do WhatsApp.
- Conversão das linhas do arquivo em objetos `Mensagem`.
- Validação das mensagens antes do processamento.
- Identificação e extração de informações de caronas por meio de IA.
- Verificação de mensagens já processadas para evitar processamento duplicado.
- Persistência dos resultados relevantes em banco de dados.
- Processamento de vários arquivos de uma só vez, com barra de progresso.
- Registro de erros durante o processamento por meio do módulo `logging`.

## Estrutura do pacote

```text
projeto/
├── conversas/                  # Arquivos .txt exportados do WhatsApp
├── whats_parsers/
│   ├── __init__.py             # Interface pública do pacote
│   ├── database.py             # Criação e configuração das tabelas
│   ├── msg_parser_ai.py        # Interpretação das mensagens com IA
│   ├── repository.py           # Consultas e persistência dos resultados
│   ├── txt_parser.py           # Leitura dos arquivos e objetos Mensagem
│   ├── utils.py                # Funções auxiliares
│   └── whatsparser.py          # Orquestração do processamento
├── .env                        # Variáveis de ambiente
├── main.py                     # Ponto de entrada da aplicação
└── README.md
```


## Requisitos

- Python instalado.
- Uma chave de API válida para o provedor de IA configurado em `msg_parser_ai.py`.
- Arquivos de conversa exportados do WhatsApp no formato `.txt`.

## Instalação

Clone o repositório e entre no diretório do projeto:

```bash
git clone <URL_DO_REPOSITORIO>
cd <DIRETORIO_DO_PROJETO>
```

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate
```

No Windows, a ativação pode ser feita com:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências utilizadas pelo projeto:

```bash
pip install -r requirements.txt
```

## Configuração

Crie um arquivo `.env` na raiz do projeto e configure a chave de API utilizada pelo parser de IA:

```env
OPENAI_API_KEY=sua-chave-de-api
```

## Preparando as conversas

Coloque os arquivos `.txt` exportados do WhatsApp no diretório `conversas/`, na raiz do projeto.

Por padrão, `WhatsAppProcessor` procura arquivos `.txt` diretamente nesse diretório. Para usar outro local, informe o caminho ao instanciar a classe.

```text
conversas/
├── grupo_carona_1.txt
├── grupo_carona_2.txt
└── grupo_carona_3.txt
```


## Fluxo de processamento

Ao executar `WhatsAppProcessor.process()`, o pacote realiza as seguintes etapas:

1. **Inicialização do banco:** ao criar o processador, `criar_tabelas()` é chamado para garantir que as tabelas estejam inicializadas.
2. **Busca dos arquivos:** o processador procura arquivos com extensão `.txt` no diretório informado.
3. **Leitura das mensagens:** `txt_to_object_msg_parser()` converte o conteúdo dos arquivos em objetos `Mensagem`.
4. **Validação:** mensagens que não passam por `Mensagem.is_valid()` são ignoradas.
5. **Deduplicação:** `verificar_mensagem_processada()` verifica se a mensagem já foi registrada. Mensagens já processadas são ignoradas.
6. **Interpretação com IA:** `MsgParserAI.convert()` interpreta as mensagens ainda não processadas.
7. **Persistência:** resultados marcados como relevantes (`result.mensagem_relevante`) são enviados para `salvar_resultado()`.

Erros ocorridos durante o processamento de uma mensagem são registrados no `logging`, e o processamento continua para as mensagens seguintes.

## Observações

- O processador lê apenas arquivos `.txt` que estejam diretamente no diretório informado; a busca não é recursiva.
- Mensagens inválidas ou já processadas não são enviadas novamente ao parser de IA.
- De acordo com o fluxo atual, somente resultados considerados relevantes são salvos.
- O processamento é síncrono: cada mensagem é interpretada antes de o processamento seguir para a próxima.
- As conversas podem conter dados pessoais. Utilize apenas arquivos aos quais você tenha autorização de acesso e considere as políticas de privacidade do provedor de IA configurado, já que o conteúdo das mensagens pode ser enviado para processamento externo.
