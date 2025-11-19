# 🤖 AI Pipeline Analyzer

> **Sistema inteligente de análise automática de erros em pipelines Azure DevOps**  
> Usa IA (ChatGPT ou Gemini AI) para diagnosticar falhas e sugerir correções

![Status](https://img.shields.io/badge/status-✅%20Production%20Ready-green)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![AI](https://img.shields.io/badge/AI-ChatGPT%20%7C%20Gemini-purple)
![Gemini](https://img.shields.io/badge/Google-Gemini%20AI-4285F4)
![License](https://img.shields.io/badge/license-MIT-blue)

---

## 📑 Índice

- [🎯 O que faz?](#-o-que-faz)
- [🚀 Quick Start (5 minutos)](#-quick-start-5-minutos)
- [📊 Como Funciona (Fluxo Visual)](#-como-funciona-fluxo-visual)
- [⚙️ Configuração Completa](#️-configuração-completa)
  - [Opção 1: Gemini AI (Google)](#opção-1-gemini-ai-google---recomendado)
  - [Opção 2: ChatGPT (OpenAI)](#opção-2-chatgpt-openai)
- [🏢 Deploy no Azure DevOps](#-deploy-no-azure-devops)
- [📁 Estrutura do Projeto](#-estrutura-do-projeto)
- [🔧 Customização](#-customização)
- [🆘 Troubleshooting](#-troubleshooting)
- [📊 Exemplos de Análise](#-exemplos-de-análise)

---

## 🎯 O que faz?

Quando um **build falha** no Azure DevOps, o sistema automaticamente:

```
Build Falha → Webhook → Coleta Logs → Analisa com IA → Diagnóstico → Salva Resultado
```

✅ **Coleta** logs de erro automaticamente  
✅ **Lista** arquivos afetados no commit  
✅ **Envia** para IA (ChatGPT ou Gemini)  
✅ **Recebe** diagnóstico + sugestões de correção  
✅ **Salva** análise completa para auditoria  

### 💡 Benefícios

- ⏱️ **Economia de tempo**: Diagnóstico em segundos ao invés de horas
- 🎯 **Precisão**: IA analisa contexto completo do erro
- 📚 **Aprendizado**: Sugestões educativas para o time
- 🔄 **Automação**: Zero intervenção manual necessária

---

## 🚀 Quick Start (5 minutos)

### 1️⃣ Clonar e Instalar

```powershell
# Clonar repositório
git clone <seu-repo>
cd ai-pipeline-analyzer

# Instalar dependências
pip install -r requirements.txt
```

### 2️⃣ Obter API Key do Gemini

**🔑 Gerar chave de API (GRATUITO):**

1. Acesse: https://makersuite.google.com/app/apikey
2. Faça login com sua conta Google
3. Clique em **"Create API Key"**
4. Copie a chave gerada (começa com `AIza...`)

⚠️ **Importante**: Guarde a chave em local seguro! Você não poderá vê-la novamente.

### 3️⃣ Criar arquivo .env

```powershell
# Copiar template
Copy-Item .env.example .env

# Editar
notepad .env
```

Preencha no `.env`:
```env
GEMINI_API_KEY=sua-chave-aqui
AZURE_PAT=seu-pat-aqui
```

### 4️⃣ Executar

```powershell
python -m src.main
```

✅ **Pronto!** Servidor rodando em `http://localhost:5000`

---

## 📊 Como Funciona (Fluxo Visual)

### 🔄 Fluxo Completo de Processamento

```
┌─────────────────────────────────────────────────────────────────┐
│                    AZURE DEVOPS PIPELINE                        │
│                                                                 │
│   ┌───────────┐                                                │
│   │  Build    │ ──❌ Falha                                      │
│   └───────────┘                                                │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ Webhook POST
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                  AI PIPELINE ANALYZER                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1️⃣ RECEPÇÃO DO WEBHOOK                                  │  │
│  │     ├─ Valida evento (build.complete + status: failed)  │  │
│  │     ├─ Extrai dados (buildId, projectName, commitId)    │  │
│  │     └─ Gera exec_id único (ex: 4_1763159201)            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  2️⃣ COLETA DE DADOS                                      │  │
│  │     ┌─────────────────┐                                  │  │
│  │     │ Timeline API    │ ── Busca task que falhou         │  │
│  │     └─────────────────┘                                  │  │
│  │     ┌─────────────────┐                                  │  │
│  │     │ Logs API        │ ── Download do log de erro       │  │
│  │     └─────────────────┘                                  │  │
│  │     ┌─────────────────┐                                  │  │
│  │     │ Items API       │ ── Lista arquivos da branch      │  │
│  │     └─────────────────┘                                  │  │
│  │     ┌─────────────────┐                                  │  │
│  │     │ Commit API      │ ── Empacota arquivos alterados   │  │
│  │     └─────────────────┘                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  3️⃣ PROCESSAMENTO DE LOGS                                │  │
│  │     ├─ Salva log completo                                │  │
│  │     ├─ Extrai apenas linhas com [error]                  │  │
│  │     ├─ Adiciona 3 linhas de contexto antes/depois        │  │
│  │     └─ Limita a 8000 caracteres                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  4️⃣ GERAÇÃO DO PROMPT                                    │  │
│  │     ├─ Lê template (prompts/prompt_exemplo1.txt)         │  │
│  │     ├─ Substitui [LOG] pelo log resumido                 │  │
│  │     ├─ Substitui [ARQUIVOS] pela lista de arquivos       │  │
│  │     └─ Salva prompt final                                │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  5️⃣ ENVIO PARA IA (Step 1)                              │  │
│  │                                                          │  │
│  │     ┌─────────────────────────────────┐                 │  │
│  │     │   AI_PROVIDER = "gemini"        │                 │  │
│  │     └─────────────┬───────────────────┘                 │  │
│  │                   │                                      │  │
│  │     ┌─────────────┴───────────────┐                     │  │
│  │     │                             │                     │  │
│  │     ▼                             ▼                     │  │
│  │  ┌──────────┐                ┌──────────┐              │  │
│  │  │ Gemini AI│                │ ChatGPT  │              │  │
│  │  │ (Google) │                │ (OpenAI) │              │  │
│  │  └──────────┘                └──────────┘              │  │
│  │     │                             │                     │  │
│  │     └─────────────┬───────────────┘                     │  │
│  │                   │                                      │  │
│  │                   ▼                                      │  │
│  │     ┌─────────────────────────────┐                     │  │
│  │     │  Resposta da IA (Step 1)    │                     │  │
│  │     │  ├─ Diagnóstico              │                     │  │
│  │     │  ├─ Causa provável            │                     │  │
│  │     │  └─ Sugestões de correção    │                     │  │
│  │     └─────────────────────────────┘                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  6️⃣ ANÁLISE DETALHADA (Step 2 - Opcional)               │  │
│  │                                                          │  │
│  │     IA solicitou arquivos específicos?                   │  │
│  │                   │                                      │  │
│  │     ┌─────────────┼─────────────┐                       │  │
│  │     │ NÃO                  SIM  │                       │  │
│  │     ▼                           ▼                       │  │
│  │  Pular      ┌──────────────────────────────┐            │  │
│  │  Step 2     │ • Busca arquivos do commit   │            │  │
│  │             │ • Lê conteúdo dos arquivos   │            │  │
│  │             │ • Gera novo prompt (Step 2)  │            │  │
│  │             │ • Envia para IA novamente    │            │  │
│  │             └──────────────────────────────┘            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  7️⃣ SALVAMENTO DOS RESULTADOS                            │  │
│  │                                                          │  │
│  │  log_piperros/                                           │  │
│  │    ├─ {exec_id}_log.txt              (log resumido)     │  │
│  │    └─ {exec_id}_branch_files.txt     (lista arquivos)   │  │
│  │                                                          │  │
│  │  prompts/                                                │  │
│  │    ├─ {exec_id}_prompt_llm.txt       (prompt step 1)    │  │
│  │    └─ {exec_id}_prompt_llm_step2.txt (prompt step 2)    │  │
│  │                                                          │  │
│  │  ai_response/                                            │  │
│  │    ├─ {exec_id}_gemini_response.txt  (análise IA)       │  │
│  │    └─ {exec_id}_step2_gemini_response.txt               │  │
│  │                                                          │  │
│  │  out/                                                    │  │
│  │    └─ {exec_id}_output.txt           (📌 SAÍDA FINAL)   │  │
│  │                                                          │  │
│  │  azure_files/{exec_id}_{commit}/                         │  │
│  │    └─ commit_files.zip               (arquivos commit)   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│                           ▼                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  8️⃣ RESPOSTA HTTP                                        │  │
│  │     └─ 200 OK + JSON com análise completa                │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### 🎭 Análise em Duas Etapas

**Step 1: Análise Inicial**
```
Log de erro + Lista de arquivos → IA → Diagnóstico
```
- Se IA conseguir resolver → ✅ FIM
- Se IA precisar ver código → ➡️ Step 2

**Step 2: Análise Detalhada (quando necessário)**
```
Conteúdo dos arquivos → IA → Análise aprofundada
```
- Sistema detecta solicitação na resposta Step 1
- Busca arquivos específicos do commit
- Envia novo prompt com código-fonte
- IA retorna diagnóstico mais preciso

---

## ⚙️ Configuração Completa

### 📋 Pré-requisitos

- ✅ Python 3.8 ou superior
- ✅ Conta GCP com Vertex AI habilitado **OU** Conta OpenAI
- ✅ Azure DevOps com permissão para criar webhooks
- ✅ Personal Access Token (PAT) do Azure DevOps

---

### Opção 1: Gemini AI (Google) - Recomendado

#### 🔑 Obter API Key do Gemini

**Passo 1: Gerar chave (GRATUITO)**

1. 🌐 Acesse: https://makersuite.google.com/app/apikey
2. 🔐 Faça login com sua conta Google
3. ➕ Clique em **"Create API Key"** ou **"Get API Key"**
4. 📋 Copie a chave gerada (formato: `AIzaSy...`)

⚠️ **Importante**: 
- A chave é exibida apenas uma vez
- Guarde em local seguro
- Não compartilhe publicamente
- Tier gratuito: 60 requisições/minuto

**Passo 2: Modelos Disponíveis**

| Modelo | Velocidade | Custo | Recomendação |
|--------|-----------|-------|--------------|
| `gemini-2.5-pro` | Média | Médio | ✅ **Recomendado** - Melhor qualidade |
| `gemini-1.5-flash` | Rápida | Baixo | ⚡ Respostas rápidas |
| `gemini-1.5-pro` | Lenta | Alto | 🎯 Análises complexas |

#### ⚙️ Configurar Localmente

**1. Criar arquivo .env**
```powershell
Copy-Item .env.example .env
notepad .env
```

**2. Preencher variáveis (`.env`)**

```env
# ============================================================================
# GEMINI AI (Google)
# ============================================================================
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# ============================================================================
# AZURE DEVOPS
# ============================================================================
AZURE_PAT=seu-personal-access-token-aqui

# ============================================================================
# SELEÇÃO DO PROVEDOR DE IA (opcional - padrão: gemini)
# ============================================================================
# AI_PROVIDER=gemini  # ou "chatgpt"

# ============================================================================
# OPENAI/CHATGPT (apenas se AI_PROVIDER=chatgpt)
# ============================================================================
# OPENAI_API_KEY=sk-proj-xxxxx
```

⚠️ **Notas importantes:**
- `GEMINI_API_KEY` é obrigatória (começa com `AIza...`)
- `AZURE_PAT` é necessário para integração com Azure DevOps
- Funciona em qualquer ambiente (local, Docker, Kubernetes)
- Sem necessidade de projeto GCP ou Service Account

**3. Configurar provedor em config.py**
```python
# src/config.py
AI_PROVIDER = "gemini"  # ✅ Padrão
GEMINI_MODEL = "gemini-2.5-pro"  # Pode alterar
```

**4. Testar**
```powershell
python -m src.main
```

✅ **Esperado:**
```
[Exec test] 🚀 Configurando Gemini AI...
[Exec test] 🤖 Model: gemini-2.5-pro
[Exec test] 📤 Enviando prompt para Gemini AI...
[Exec test] ✅ Resposta recebida do Gemini AI com sucesso!
```

---

### Opção 2: ChatGPT (OpenAI)

#### 🔑 Obter API Key

1. Acesse: https://platform.openai.com/api-keys
2. Clique: **"+ Create new secret key"**
3. Nome: `AI Pipeline Analyzer`
4. Copie a chave (⚠️ exibida apenas uma vez)

#### ⚙️ Configurar

**1. Criar .env**
```powershell
Copy-Item .env.example .env
notepad .env
```

**2. Preencher**
```env
OPENAI_API_KEY=sk-proj-xxxxx...
AZURE_PAT=seu-pat-aqui
```

**3. Configurar provedor**
```python
# src/config.py
AI_PROVIDER = "chatgpt"  # ✅
```

**4. Testar**
```powershell
python test_chatgpt_integration.py
```

---

### 🔐 Obter Azure DevOps PAT

1. Acesse: `https://dev.azure.com/<sua-org>/_usersSettings/tokens`
2. Clique: **"+ New Token"**
3. Configure:
   - **Name**: `AI Pipeline Analyzer`
   - **Organization**: Selecione sua organização
   - **Scopes**: Selecione **Build (Read)**
4. Clique: **"Create"**
5. ⚠️ **Copie o token imediatamente** (não será exibido novamente)

Adicione no `.env`:
```env
AZURE_PAT=seu-token-copiado-aqui
```

---

## 🏢 Deploy no Azure DevOps

### 📝 Configurar Webhook

**1. Abrir Service Hooks**
- Acesse seu projeto no Azure DevOps
- Vá em: **Project Settings** → **Service Hooks**

**2. Criar Webhook**
- Clique: **"+ Create subscription"**
- Selecione: **Web Hooks**
- Clique: **"Next"**

**3. Configurar Trigger**
- **Trigger on**: `Build completed`
- **Filters**:
  - Build status: `Failed`
- Clique: **"Next"**

**4. Configurar Action**
- **URL**: `http://seu-servidor:5000/webhook`
  - Se local: `http://localhost:5000/webhook`
  - Se Azure: `https://seu-app.azurewebsites.net/webhook`
- **HTTP headers**: (deixe vazio)
- **Resource details to send**: `All`
- **Messages to send**: `All`

**5. Testar e Finalizar**
- Clique: **"Test"** para validar
- Clique: **"Finish"**

---

### 🚀 Deploy com Azure Pipelines

**1. Criar Variable Group**

```
Azure DevOps → Pipelines → Library → + Variable group
```

- **Nome**: `ai-pipeline-gcp-vars`
- **Variáveis**:

| Nome | Valor | Secret? |
|------|-------|---------|
| `GCP_PROJECT_ID` | `prj-qa-datalake-prd` | ❌ |
| `GCP_AUTH_KEY` | `e118e77db58223c2f21e2cbdcfef7e92765e34e8cd9fe64c0112cba40034a1d5` | ✅ **SIM** |
| `GCP_LOCATION` | `us-central1` | ❌ |
| `AZURE_PAT` | seu-pat | ✅ **SIM** |

**2. Usar Pipeline YAML**

Use o arquivo `azure-pipelines-vertex-ai.yaml` fornecido:

```yaml
variables:
  - group: ai-pipeline-gcp-vars

steps:
  - script: python -m src.main
    env:
      GCP_PROJECT_ID: $(GCP_PROJECT_ID)
      GCP_AUTH_KEY: $(GCP_AUTH_KEY)
      GCP_LOCATION: $(GCP_LOCATION)
      AZURE_PAT: $(AZURE_PAT)
```

**3. Executar Pipeline**
```powershell
git add azure-pipelines-vertex-ai.yaml
git commit -m "Add AI Pipeline Analyzer"
git push
```

---

## 📁 Estrutura do Projeto

```
ai-pipeline-analyzer/
│
├── 📄 .env                          # ⚠️ Credenciais (não commitado)
├── 📄 .env.example                  # Template de configuração
├── 📄 requirements.txt              # Dependências Python
├── 📄 README.md                     # ← Você está aqui
├── 📄 azure-pipelines-vertex-ai.yaml # Pipeline exemplo
│
├── 📂 src/
│   ├── 📄 main.py                   # 🎯 Servidor Flask (webhook)
│   ├── 📄 config.py                 # ⚙️ Configurações centralizadas
│   │
│   ├── 📂 routes/                   # APIs Azure DevOps
│   │   ├── azure_auth.py           # Autenticação
│   │   ├── azure_logs.py           # Busca logs
│   │   ├── azure_items.py          # Lista arquivos
│   │   └── azure_timeline.py       # Timeline do build
│   │
│   └── 📂 tools/                    # Ferramentas de processamento
│       ├── workflow_manager.py     # 🎭 Orquestrador principal
│       ├── ai_provider.py          # 🤖 Abstração de IA
│       ├── send_to_gemini.py       # Integração Vertex AI
│       ├── send_to_chatgpt.py      # Integração OpenAI
│       ├── summarize_log.py        # Resume logs grandes
│       ├── file_analyzer.py        # Detecta arquivos solicitados
│       ├── package_for_llm.py      # Empacota arquivos
│       └── webhook_parser.py       # Valida webhooks
│
├── 📂 prompts/                      # Templates de prompt
│   ├── prompt_exemplo1.txt         # Template Step 1
│   └── prompt_exemplo2.txt         # Template Step 2
│
├── 📂 tests/
│   └── test_chatgpt_integration.py # 🧪 Testes
│
└── 📂 Arquivos Gerados/             # 📌 CRIADOS EM RUNTIME
    │
    ├── 📂 log_piperros/             # Logs resumidos
    │   ├── {exec_id}_log.txt
    │   └── {exec_id}_branch_files.txt
    │
    ├── 📂 prompts/                  # Prompts gerados
    │   ├── {exec_id}_prompt_llm.txt
    │   └─ {exec_id}_prompt_llm_step2.txt
    │
    ├── 📂 ai_response/              # Respostas completas da IA
    │   ├── {exec_id}_gemini_response.txt
    │   └── {exec_id}_step2_gemini_response.txt
    │
    ├── 📂 out/                      # ⭐ SAÍDA FINAL
    │   └── {exec_id}_output.txt
    │
    └── 📂 azure_files/              # Arquivos do commit
        └── {exec_id}_{commit}/
            └── commit_files.zip
```

### 📦 Arquivos Gerados (Exemplo: exec_id = `4_1763159201`)

```
log_piperros/4_1763159201_log.txt                    # Log de erro resumido
log_piperros/4_1763159201_branch_files.txt           # Lista de arquivos

prompts/4_1763159201_prompt_llm.txt                  # Prompt enviado (step 1)
prompts/4_1763159201_prompt_llm_step2.txt            # Prompt step 2 (se houver)

ai_response/4_1763159201_gemini_response.txt         # Análise completa da IA
ai_response/4_1763159201_step2_gemini_response.txt   # Análise step 2

out/4_1763159201_output.txt                          # 📌 RESULTADO FINAL

azure_files/4_1763159201_abc123/commit_files.zip     # Arquivos alterados
```

---

## 🔧 Customização

### 🎨 Alterar Modelo de IA

**Gemini (Vertex AI)**
```python
# src/config.py

GEMINI_MODEL = "gemini-1.5-flash"    # ⚡ Rápido e econômico (Recomendado)
# GEMINI_MODEL = "gemini-1.5-pro"    # 🧠 Melhor qualidade, mais contexto
# GEMINI_MODEL = "gemini-pro"        # ⚖️ Equilibrado
```

**ChatGPT (OpenAI)**
```python
# src/config.py

OPENAI_MODEL = "gpt-4"               # 🧠 Mais preciso (padrão)
# OPENAI_MODEL = "gpt-3.5-turbo"     # 💰 Mais barato
```

### ⚙️ Ajustar Parâmetros

```python
# src/config.py

# Tokens máximos na resposta
GEMINI_MAX_TOKENS = 8192            # Padrão
OPENAI_MAX_TOKENS = 2000            # Padrão

# Criatividade (0.0 - 1.0)
GEMINI_TEMPERATURE = 0.7            # 0.0 = determinístico, 1.0 = criativo
OPENAI_TEMPERATURE = 0.7

# Timeout (segundos)
GEMINI_TIMEOUT = 60
OPENAI_TIMEOUT = 60

# Tamanho máximo do log resumido
MAX_LOG_CHARS = 8000                # ~2000 tokens

# Linhas de contexto ao redor de erros
CONTEXT_LINES_FOR_SUMMARY = 3       # 3 linhas antes e depois
```

### 📝 Customizar Template de Prompt

Edite os arquivos em `prompts/`:

**prompts/prompt_exemplo1.txt** (Step 1 - Análise inicial)
```
Você é um especialista em DevOps...

[COLE O TRECHO DO LOG AQUI]

[COLE A LISTA DE ARQUIVOS AQUI]
```

**prompts/prompt_exemplo2.txt** (Step 2 - Análise detalhada)
```
Você já analisou o log anteriormente...

[COLE O CONTEÚDO DOS ARQUIVOS DO COMMIT]
```

---

## 🆘 Troubleshooting

### ❌ Erros Comuns - Gemini AI

#### 🔴 "GEMINI_API_KEY not configured"
**🚨 ERRO MAIS COMUM - API Key não definida no .env!**

**Sintomas:**
```
GEMINI_API_KEY not configured in .env file
```

**Solução:**
1. Verifique se o arquivo `.env` existe na raiz do projeto
2. Confirme que `GEMINI_API_KEY` está definida:
   ```powershell
   Get-Content .env | Select-String GEMINI_API_KEY
   ```
3. Gere nova chave em: https://makersuite.google.com/app/apikey
4. Cole no `.env`:
   ```env
   GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
   ```

---

#### "google-generativeai library not installed"
```powershell
pip install google-generativeai
```

Ou reinstale todas dependências:
```powershell
pip install -r requirements.txt
```

---

#### "Invalid API Key" / "API key not valid"
**Causa**: API Key incorreta ou expirada

**Solução:**
1. Verifique se a chave começa com `AIza...`
2. Gere nova chave em: https://makersuite.google.com/app/apikey
3. Atualize no arquivo `.env`
4. Reinicie a aplicação

---

#### "Quota exceeded" / "Resource exhausted"
**Causa**: Limite de requisições gratuitas atingido (60/min no tier gratuito)

**Solução:**
1. **Aguarde 1 minuto** antes de tentar novamente
2. Verifique sua quota em: https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas
3. Considere:
   - Reduzir `GEMINI_MAX_TOKENS` em `config.py`
   - Usar modelo mais rápido: `gemini-1.5-flash`
   - Fazer upgrade para plano pago

---

#### "Content blocked by safety filters"
**Causa**: Prompt contém conteúdo considerado inadequado pelos filtros de segurança

**Solução:**
1. Revise os logs de erro sendo enviados
2. Remova conteúdo sensível (senhas, tokens, dados pessoais)
3. Ajuste configurações de safety (se necessário)

---

#### "Timeout ao conectar com Gemini AI"
**Causa**: Requisição demorou mais que o limite configurado

**Solução:**
1. Aumente timeout em `config.py`:
   ```python
   GEMINI_TIMEOUT = 120  # 2 minutos
   ```
2. Verifique sua conexão de internet
3. Tente usar modelo mais rápido: `gemini-1.5-flash`

---

### ❌ Erros Comuns - ChatGPT

#### "OPENAI_API_KEY not configured"
- Verifique se está no `.env`: `OPENAI_API_KEY=sk-proj-...`
- Teste: `$env:OPENAI_API_KEY` (PowerShell)

#### "Invalid API Key"
1. Regenere em: https://platform.openai.com/api-keys
2. Atualize no `.env`
3. Reinicie a aplicação

#### "Timeout ao conectar com ChatGPT"
1. Verifique conexão: https://status.openai.com
2. Aumente timeout em `config.py`:
   ```python
   OPENAI_TIMEOUT = 120  # 2 minutos
   ```

---

### ❌ Erros Comuns - Azure DevOps

#### "Build não acionando webhook"
1. **Verifique URL**:
   - Teste: `curl -X POST http://localhost:5000/webhook`
2. **Verifique filtros**:
   - Status deve ser: `Failed`
   - Tipo deve ser: `Build completed`
3. **Verifique logs**:
   - Azure DevOps → Service Hooks → History

#### "Erro ao obter logs - 401 Unauthorized"
- **PAT expirado**: Gere novo token
- **Permissões insuficientes**: Token precisa de **Build (Read)**
- **Organização errada**: Verifique `AZURE_ORGANIZATION` em `config.py`

#### "Nenhum arquivo retornado da branch"
- Branch pode estar vazia
- Commit pode não ter arquivos alterados
- Verifique se `branch_name` está correto no webhook

---

### 🔍 Debug Mode

```python
# src/config.py
FLASK_DEBUG = True  # Ativa logs detalhados
LOG_LEVEL = "DEBUG"  # Mostra tudo no console
```

Execute e veja logs completos:
```powershell
python -m src.main
```

---

## 📊 Exemplos de Análise

### 📥 Exemplo 1: Erro de Dependência

**Input (Log):**
```
##[error]E: Version '1:2.47.2-0.2' for 'git' was not found
##[error]Package git is not available in any configured source
##[error]ERROR: failed to build: failed to solve with frontend dockerfile.v0
```

**Output (Análise da IA):**
```
=== DIAGNÓSTICO ===

Causa Provável:
A versão específica do git (1:2.47.2-0.2) não está disponível 
nos repositórios Debian configurados no Dockerfile.

Soluções Recomendadas:

1️⃣ Remover pinning de versão (RECOMENDADO)
   Linha 17-25 em /devops/docker/Dockerfile:
   
   ANTES:
   RUN apt-get install -y git=1:2.47.2-0.2
   
   DEPOIS:
   RUN apt-get install -y git

2️⃣ Usar versão anterior estável
   RUN apt-get install -y git=2:2.43.0-1

3️⃣ Adicionar repositório de backports
   RUN echo "deb http://deb.debian.org/debian trixie-backports main" >> /etc/apt/sources.list
   RUN apt-get update
   RUN apt-get install -y git=1:2.47.2-0.2

Arquivos para Revisar:
• /devops/docker/Dockerfile (linhas 17-25)

--- Tokens Utilizados ---
Entrada: 1250 tokens
Saída: 340 tokens
Total: 1590 tokens
```

---

### 📥 Exemplo 2: Erro de Compilação Python

**Input (Log):**
```
##[error]ModuleNotFoundError: No module named 'pandas'
##[error]File "src/data_processor.py", line 5, in <module>
##[error]    import pandas as pd
```

**Output (Step 1):**
```
=== DIAGNÓSTICO INICIAL ===

Causa: Dependência 'pandas' não está instalada

Solução: Adicione pandas no requirements.txt

Para análise mais detalhada, preciso ver:
- requirements.txt
- src/data_processor.py
```

**Sistema detecta solicitação → Step 2**

**Output (Step 2 - Análise Detalhada):**
```
=== ANÁLISE DETALHADA ===

Analisando requirements.txt:
✅ numpy==1.24.0
✅ requests==2.31.0
❌ pandas NÃO ENCONTRADO

Analisando src/data_processor.py:
Linha 5: import pandas as pd
Linha 12: df = pd.DataFrame(data)
Linha 18: df.to_csv('output.csv')

SOLUÇÃO DEFINITIVA:

1️⃣ Adicione no requirements.txt:
   pandas==2.1.0

2️⃣ Reinstale dependências no pipeline:
   pip install -r requirements.txt

3️⃣ Se usar Docker, rebuilde a imagem:
   docker build -t myapp .
```

---

## 💰 Custos Estimados

### Gemini via Vertex AI

| Modelo | Input (1M tokens) | Output (1M tokens) | Por Análise* |
|--------|-------------------|-------------------|--------------|
| **gemini-1.5-flash** ⚡ | $0.075 | $0.30 | ~$0.0003 |
| **gemini-1.5-pro** 🧠 | $1.25 | $5.00 | ~$0.005 |
| **gemini-pro** ⚖️ | $0.50 | $1.50 | ~$0.002 |

*Baseado em ~2K tokens de entrada e ~500 tokens de saída

### ChatGPT (OpenAI)

| Modelo | Input (1M tokens) | Output (1M tokens) | Por Análise* |
|--------|-------------------|-------------------|--------------|
| **gpt-3.5-turbo** 💰 | $0.50 | $1.50 | ~$0.002 |
| **gpt-4** 🧠 | $30.00 | $60.00 | ~$0.09 |
| **gpt-4-turbo** ⚡ | $10.00 | $30.00 | ~$0.03 |

### 📊 Custo Mensal Estimado

**Cenário: 50 builds falhando por mês**

| Provedor | Modelo | Custo/Mês |
|----------|--------|-----------|
| Vertex AI | gemini-1.5-flash | **$0.015** ⭐ MAIS BARATO |
| Vertex AI | gemini-1.5-pro | $0.25 |
| OpenAI | gpt-3.5-turbo | $0.10 |
| OpenAI | gpt-4 | $4.50 |

**Recomendação**: Use **gemini-1.5-flash** para melhor custo-benefício

---

## 🔐 Segurança

### ✅ Boas Práticas Implementadas

- 🔒 **Credenciais em .env**: Nunca no código
- 🚫 **.gitignore**: `.env` nunca é commitado
- 🔑 **Secrets no Azure**: Variáveis sensíveis marcadas como Secret
- ⏱️ **Timeouts**: Previne travamentos (60s padrão)
- 🛡️ **Validação de entrada**: Webhooks são validados
- 📝 **Logs sem dados sensíveis**: Tokens não aparecem nos logs

### ⚠️ NUNCA Faça Isso!

❌ Commitar arquivo `.env`  
❌ Colocar credenciais direto no código  
❌ Compartilhar `GCP_AUTH_KEY` ou `OPENAI_API_KEY`  
❌ Usar API Keys em repositórios públicos  

### 🔐 Se Credencial Vazar

**GCP:**
1. Acesse: https://console.cloud.google.com/apis/credentials
2. Delete a API Key comprometida
3. Gere nova e atualize `.env`

**OpenAI:**
1. Acesse: https://platform.openai.com/api-keys
2. Revogue a chave comprometida
3. Gere nova e atualize `.env`

---

## 🎯 Roadmap / Melhorias Futuras

### 🔜 Fase 2: Notificações
- [ ] Enviar análise por email
- [ ] Integração com Slack/Microsoft Teams
- [ ] Criar tickets automáticos no Azure Boards

### 🔜 Fase 3: Persistência
- [ ] Banco de dados para histórico
- [ ] Dashboard web para visualizar análises
- [ ] Relatórios estatísticos de erros

### 🔜 Fase 4: Inteligência Avançada
- [ ] Cache de respostas similares
- [ ] Aprendizado com histórico de soluções
- [ ] Suporte a mais modelos de IA (Claude, LLaMA)

---

## 📚 Recursos Úteis

### 🔗 Links Importantes

**Google Cloud Platform:**
- 📖 [Documentação Vertex AI](https://cloud.google.com/vertex-ai/docs)
- 🔑 [Console GCP](https://console.cloud.google.com)
- 💰 [Preços Vertex AI](https://cloud.google.com/vertex-ai/pricing)
- 🚨 [Status GCP](https://status.cloud.google.com/)

**OpenAI:**
- 📖 [Documentação API](https://platform.openai.com/docs)
- 🔑 [Gerenciar Keys](https://platform.openai.com/api-keys)
- 💰 [Preços](https://openai.com/pricing)
- 📊 [Monitorar Uso](https://platform.openai.com/usage)
- 🚨 [Status OpenAI](https://status.openai.com)

**Azure DevOps:**
- 📖 [Documentação Service Hooks](https://docs.microsoft.com/azure/devops/service-hooks/)
- 🔑 [Gerenciar PATs](https://dev.azure.com/_usersSettings/tokens)
- 📖 [Build REST API](https://docs.microsoft.com/rest/api/azure/devops/build/)

---

## 📄 Licença

MIT License - Use livremente, modifique e distribua.

---

## ✅ Checklist de Setup Completo

### Desenvolvimento Local
- [ ] Python 3.8+ instalado
- [ ] Repositório clonado
- [ ] Dependências instaladas (`pip install -r requirements.txt`)
- [ ] Arquivo `.env` criado e preenchido
- [ ] Provedor de IA escolhido em `config.py`
- [ ] Credenciais GCP ou OpenAI configuradas
- [ ] Azure PAT obtido e configurado
- [ ] Teste executado com sucesso
- [ ] Servidor Flask iniciado
- [ ] Webhook testado localmente

### Azure DevOps
- [ ] Variable Group criado
- [ ] Variáveis adicionadas (com secrets)
- [ ] Webhook configurado no projeto
- [ ] URL do webhook correta
- [ ] Filtros configurados (Build Failed)
- [ ] Teste de webhook bem-sucedido
- [ ] Pipeline YAML commitado
- [ ] Deploy executado

### Segurança
- [ ] `.env` no `.gitignore`
- [ ] Credenciais não commitadas
- [ ] Secrets marcados no Azure DevOps
- [ ] API Keys rotacionadas periodicamente

---

## 🎊 Pronto para Usar!

```powershell
# 1. Configure
Copy-Item .env.example .env
notepad .env  # Preencha suas credenciais

# 2. Instale
pip install -r requirements.txt

# 3. Execute
python -m src.main

# 4. Teste
# Faça um build falhar no Azure DevOps
# Aguarde a análise automática! 🤖
```

---

**Desenvolvido com ❤️ para análise inteligente de pipelines**

🚀 **Versão 2.0** - Agora com suporte a Vertex AI!  
📅 **Última atualização**: 18 de novembro de 2025

