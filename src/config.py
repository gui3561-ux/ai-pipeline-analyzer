"""
Configura��o centralizada do AI Pipeline Analyzer

Este arquivo cont�m todas as configura��es necess�rias para o funcionamento do sistema
de an�lise autom�tica de falhas em pipelines Azure DevOps usando IA.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar vari�veis de ambiente do arquivo .env
load_dotenv()

# ============================================================================
# SELE��O DO PROVEDOR DE IA
# ============================================================================
# Define qual servi�o de IA ser� usado para analisar os logs de erro
# Op��es dispon�veis:
#   - "chatgpt": Usa OpenAI GPT-4 (pago, mais preciso)
#   - "gemini": Usa Google Gemini (gratuito at� certo limite, bom desempenho)
AI_PROVIDER = "gemini"

# ============================================================================
# CONFIGURA��ES DO AZURE DEVOPS
# ============================================================================
# AZURE_ORGANIZATION: Nome da sua organiza��o no Azure DevOps
#   Exemplo: Se sua URL � https://dev.azure.com/minhaempresa, ent�o "minhaempresa"
AZURE_ORGANIZATION = "dasadevops"

# AZURE_PAT: Personal Access Token para autentica��o no Azure DevOps
#   Como obter: https://dev.azure.com/{sua-org}/_usersSettings/tokens
#   Permiss�es necess�rias: Build (Read)
#   IMPORTANTE: Mantenha este token secreto! Defina no arquivo .env
AZURE_PAT = os.getenv("AZURE_PAT", "")

# ============================================================================
# CONFIGURA��ES DO OPENAI/CHATGPT
# ============================================================================
# Configura��es usadas quando AI_PROVIDER = "chatgpt"

# OPENAI_API_KEY: Chave de API do OpenAI
#   Como obter: https://platform.openai.com/api-keys
#   Formato: sk-proj-xxxxxxxxxxxxx
#   IMPORTANTE: Defina no arquivo .env
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# OPENAI_API_ENDPOINT: Endpoint da API do OpenAI
#   Normalmente n�o precisa mudar
OPENAI_API_ENDPOINT = "https://api.openai.com/v1/chat/completions"

# OPENAI_MODEL: Modelo de IA a ser usado
#   Op��es:
#     - "gpt-4": Mais preciso, mais caro ($0.03/1K tokens)
#     - "gpt-4-turbo": Mais r�pido, mais barato
#     - "gpt-3.5-turbo": Mais r�pido e barato, menor qualidade
OPENAI_MODEL = "gpt-4"

# OPENAI_MAX_TOKENS: N�mero m�ximo de tokens na resposta
#   1 token � 4 caracteres em portugu�s
#   2000 tokens � 8000 caracteres ou ~1500 palavras
#   Aumentar se precisar de respostas mais longas
OPENAI_MAX_TOKENS = 2000

# OPENAI_TEMPERATURE: Controla a criatividade da resposta
#   0.0 = Mais determin�stico e focado
#   1.0 = Mais criativo e variado
#   Recomendado: 0.7 para an�lise t�cnica
OPENAI_TEMPERATURE = 0.7

# OPENAI_TIMEOUT: Tempo m�ximo de espera pela resposta (em segundos)
#   Se a API demorar mais que isso, retorna erro de timeout
OPENAI_TIMEOUT = 60

# ============================================================================
# CONFIGURA��ES DO GOOGLE CLOUD PLATFORM / VERTEX AI
# ============================================================================
# Configura��es usadas quando AI_PROVIDER = "gemini"
# Utiliza Vertex AI no GCP para acesso ao Gemini
#
# AUTENTICA��O:
# Este projeto usa Application Default Credentials (ADC) automaticamente:
#   - Em produ��o (GKE/Cloud Run): Usa Service Account do namespace/runtime
#   - Desenvolvimento local: Usa 'gcloud auth application-default login'
#   - N�o � necess�rio GCP_AUTH_KEY (removido para seguir best practices)
#
# REQUISITOS:
#   - Service Account precisa ter role "Vertex AI User" (roles/aiplatform.user)
#   - Vertex AI API habilitada no projeto GCP

# GCP_PROJECT_ID: ID do projeto GCP onde o Vertex AI est� habilitado
#   Exemplo: prj-qa-datalake-prd
#   IMPORTANTE: Defina no arquivo .env
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "prj-qa-datalake-prd")

# GCP_LOCATION: Regi�o GCP onde o Vertex AI est� dispon�vel
#   Op��es: us-central1, us-east1, europe-west1, asia-southeast1
#   Recomendado: us-central1 (maior disponibilidade)
GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")

# GEMINI_API_KEY: Chave de API do Google Gemini AI
#   Como obter: https://makersuite.google.com/app/apikey
#   Formato: AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
#   IMPORTANTE: Defina no arquivo .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# GEMINI_MODEL: Modelo Gemini a ser usado via Vertex AI
#   Op��es:
#     - "gemini-pro": Modelo padr�o, equilibrado
#     - "gemini-1.5-pro": Melhor qualidade, mais contexto (1M tokens)
#     - "gemini-1.5-flash": Mais r�pido e econ�mico (recomendado)
#     - "gemini-2.0-flash-exp": Experimental, mais recente
GEMINI_MODEL = "gemini-2.5-pro"

# GEMINI_MAX_TOKENS: N�mero m�ximo de tokens na resposta
#   Gemini suporta at� 1 milh�o de tokens de contexto
#   Para an�lise de logs, 100k-1M � adequado
GEMINI_MAX_TOKENS = 8192

# GEMINI_TEMPERATURE: Controla a criatividade da resposta
#   0.0 = Mais determin�stico e focado
#   1.0 = Mais criativo e variado
#   Recomendado: 0.7 para an�lise t�cnica
GEMINI_TEMPERATURE = 0.7

# GEMINI_TIMEOUT: Tempo m�ximo de espera pela resposta (em segundos)
#   Vertex AI pode demorar mais com prompts grandes
GEMINI_TIMEOUT = 60

# ============================================================================
# CONFIGURA��ES DO SERVIDOR FLASK
# ============================================================================
# Flask � usado para receber webhooks do Azure DevOps

# FLASK_DEBUG: Ativa modo de debug (logs detalhados, auto-reload)
#   True: Desenvolvimento (mostra erros detalhados)
#   False: Produ��o (mais seguro)
FLASK_DEBUG = True

# FLASK_PORT: Porta onde o servidor vai escutar
#   Padr�o: 5000
#   O webhook do Azure DevOps deve apontar para: http://seu-servidor:5000/webhook
FLASK_PORT = 5000

# FLASK_HOST: Interface de rede onde o servidor escuta
#   "127.0.0.1": Apenas local (n�o aceita conex�es externas)
#   "0.0.0.0": Todas as interfaces (aceita conex�es externas)
FLASK_HOST = "127.0.0.1"

# ============================================================================
# CONFIGURA��ES DE LOGGING
# ============================================================================
# Controla como os logs do sistema s�o exibidos no console

# LOG_LEVEL: N�vel de detalhamento dos logs
#   "DEBUG": Tudo (muito verboso, �til para desenvolvimento)
#   "INFO": Informa��es importantes (recomendado)
#   "WARNING": Apenas avisos e erros
#   "ERROR": Apenas erros
LOG_LEVEL = "INFO"

# LOG_FORMAT: Formato das mensagens de log
#   %(asctime)s: Data/hora
#   %(name)s: Nome do m�dulo
#   %(levelname)s: N�vel (INFO, ERROR, etc)
#   %(message)s: Mensagem do log
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ============================================================================
# CONFIGURA��ES DE PROCESSAMENTO DE LOGS
# ============================================================================
# Controla como os logs de erro s�o processados antes de enviar para a IA

# CONTEXT_LINES_FOR_SUMMARY: N�mero de linhas de contexto ao redor de cada erro
#   Exemplo: 3 significa pegar 3 linhas antes e 3 depois de cada erro
#   �til para entender o contexto do erro sem enviar o log inteiro
CONTEXT_LINES_FOR_SUMMARY = 3

# MAX_LOG_CHARS: Tamanho m�ximo do log resumido (em caracteres)
#   Se o log for maior, ser� truncado para os �ltimos MAX_LOG_CHARS caracteres
#   8000 caracteres � 2000 tokens � 1500 palavras
#   Ajustar conforme limite do modelo de IA usado
MAX_LOG_CHARS = 8000

# TIMEOUT_API: Timeout padr�o para chamadas � API do Azure DevOps (em segundos)
#   Tempo m�ximo de espera ao buscar logs, arquivos, etc.
TIMEOUT_API = 60

# ============================================================================
# CONFIGURA��ES DE DIRET�RIOS
# ============================================================================
# Define onde os arquivos gerados ser�o salvos
# Todos os caminhos s�o calculados automaticamente a partir da localiza��o deste arquivo

# PROJECT_ROOT: Diret�rio raiz do projeto
#   Calculado automaticamente: pasta pai de src/
PROJECT_ROOT = Path(__file__).parent.parent

# LOG_DIR: Diret�rio onde os logs de erro do Azure DevOps s�o salvos
#   Estrutura: {exec_id}_log.txt, {exec_id}_branch_files.txt
LOG_DIR = PROJECT_ROOT / "log_piperros"

# PROMPTS_DIR: Diret�rio onde os prompts gerados s�o salvos
#   Cont�m o template base e os prompts preenchidos para cada execu��o
#   Estrutura: {exec_id}_prompt_llm.txt
PROMPTS_DIR = PROJECT_ROOT / "prompts"

# AZURE_FILES_DIR: Diret�rio onde os arquivos do commit s�o empacotados
#   Cont�m os arquivos alterados no commit que causou a falha
#   Estrutura: azure_files/{exec_id}_{commit_id}/
AZURE_FILES_DIR = PROJECT_ROOT / "azure_files"

# OUT_DIR: Diret�rio de sa�da final
#   Cont�m a resposta final do LLM (step 2 se houver, sen�o step 1)
#   Estrutura: out/{exec_id}_output.txt
OUT_DIR = PROJECT_ROOT / "out"

# AI_RESPONSE_DIR: Diret�rio onde as respostas da IA s�o salvas (hist�rico completo)
#   Estrutura: {exec_id}_chatgpt_response.txt ou {exec_id}_gemini_response.txt
AI_RESPONSE_DIR = PROJECT_ROOT / "ai_response"

# TESTS_DIR: Diret�rio de testes
#   Cont�m os testes automatizados do sistema
TESTS_DIR = PROJECT_ROOT / "tests"

# Criar diret�rios automaticamente se n�o existirem
# exist_ok=True: N�o d� erro se o diret�rio j� existir
LOG_DIR.mkdir(exist_ok=True)
PROMPTS_DIR.mkdir(exist_ok=True)
AZURE_FILES_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)
AI_RESPONSE_DIR.mkdir(exist_ok=True)

# ============================================================================
# CONFIGURA��ES DE TEMPLATES E ARQUIVOS DE CONTROLE
# ============================================================================

# PROMPT_TEMPLATE_PATH: Caminho do template de prompt base
#   Este arquivo cont�m o template com placeholders que ser�o substitu�dos
#   pelos logs e lista de arquivos reais
PROMPT_TEMPLATE_PATH = PROMPTS_DIR / "prompt_exemplo1.txt"

# CONTROL_FILE_PATH: Arquivo que controla os IDs sequenciais das execu��es
#   Cada execu��o recebe um ID �nico: {sequencial}_{timestamp}
#   Exemplo: 1_1763159201, 2_1763159215, etc.
CONTROL_FILE_PATH = PROJECT_ROOT / "src" / "id_control.txt"

