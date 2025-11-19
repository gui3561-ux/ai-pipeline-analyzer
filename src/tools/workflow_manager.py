"""
Módulo para orquestração do workflow de análise de builds falhados.
Centraliza toda a lógica de processamento do webhook.
"""
import os
from typing import Dict, Any
from .logging_helper import log, set_current_exec_id
from .exec_id_generator import generate_exec_id
from .webhook_parser import extract_webhook_data
from .file_analyzer import (
    check_if_files_requested,
    extract_requested_files,
    fetch_files_content
)
from .package_for_llm import package_commit_files
from .summarize_log import summarize_log_file
from .ai_provider import send_prompt_to_ai, save_ai_response, get_provider_name
from ..routes.azure_timeline import get_timeline_records, find_failed_task
from ..routes.azure_logs import get_log_content, get_specific_log, fetch_all_logs_content
from ..routes.azure_items import list_branch_files
from ..config import AI_RESPONSE_DIR


def setup_directories(exec_id: str, base_dir: str) -> Dict[str, str]:
    """
    Cria estrutura de diretórios e retorna caminhos importantes.
    
    Args:
        exec_id: ID da execução
        base_dir: Diretório base do projeto
    
    Returns:
        dict: Dicionário com caminhos (logs_dir, prompts_dir, out_dir, log_path, branch_files_path, output_path)
    """
    logs_dir = os.path.abspath(os.path.join(base_dir, '..', 'log_piperros'))
    prompts_dir = os.path.abspath(os.path.join(base_dir, '..', 'prompts'))
    out_dir = os.path.abspath(os.path.join(base_dir, '..', 'out'))
    
    os.makedirs(logs_dir, exist_ok=True)
    os.makedirs(prompts_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    
    return {
        'logs_dir': logs_dir,
        'prompts_dir': prompts_dir,
        'out_dir': out_dir,
        'log_path': os.path.join(logs_dir, f"{exec_id}_log.txt"),
        'branch_files_path': os.path.join(logs_dir, f"{exec_id}_branch_files.txt"),
        'output_path': os.path.join(out_dir, f"{exec_id}_output.txt"),
    }


def fetch_failed_build_log(project_name: str, build_id: str) -> str:
    """
    Busca o log da task que falhou usando a Timeline API.
    
    Args:
        project_name: Nome do projeto
        build_id: ID do build
    
    Returns:
        str: Conteúdo do log de erro
    """
    log("Buscando log da falha (Timeline API)...")
    timeline_records = get_timeline_records(project_name, build_id)
    
    # Find the failed task
    failed_record = find_failed_task(timeline_records)
    
    # If no Task-type failure found, look for any failed record
    if not failed_record:
        for rec in timeline_records:
            if rec.get('result') == 'failed':
                failed_record = rec
                break

    if failed_record:
        task_name = failed_record.get('name') or failed_record.get('displayName') or '<unknown>'
        log_info = failed_record.get('log') or {}
        log_id = log_info.get('id')
        log_url = log_info.get('url')

        task_log = ''
        if log_url:
            log("Buscando conteúdo do log da task via log.url...")
            task_log = get_log_content(log_url)
        elif log_id is not None:
            log(f"Buscando conteúdo do log da task via logs API (id={log_id})...")
            task_log = get_specific_log(project_name, build_id, log_id)
        else:
            log("Buscando lista de logs do build para localizar o log da task...")
            task_log = fetch_all_logs_content(project_name, build_id)

        log(f"\n--- Failed Task: {task_name} ---")
        log(task_log[:1000] + "..." if len(task_log) > 1000 else task_log)
        return task_log
    else:
        log("Nenhuma task específica falhou. Concatenando todos os logs do build...")
        return fetch_all_logs_content(project_name, build_id)


def save_and_summarize_log(log_content: str, log_path: str) -> None:
    """
    Salva o log em arquivo e o substitui por uma versão resumida.
    
    Args:
        log_content: Conteúdo completo do log
        log_path: Caminho do arquivo onde salvar
    """
    try:
        log(f"Salvando log completo em {log_path}...")
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write(log_content)
        
        # Criar caminho para arquivo temporário de resumo
        summary_path = log_path.replace('_log.txt', '_summary.txt')
        
        log("Gerando resumo do log com summarize_log_file()...")
        summarize_log_file(log_path, summary_path, context_lines=3, max_chars=8000)
        
        # Ler o resumo gerado
        if os.path.exists(summary_path):
            with open(summary_path, 'r', encoding='utf-8') as f:
                summary = f.read()
            
            if summary and summary.strip():
                log(f"Resumo gerado com sucesso. Tamanho: {len(summary)} caracteres")
                log("Sobrescrevendo arquivo com resumo...")
                with open(log_path, 'w', encoding='utf-8') as f:
                    f.write(summary)
                log(f"✅ Log resumido salvo em {log_path}")
                
                # Remover arquivo temporário de resumo
                os.remove(summary_path)
            else:
                log("⚠️  Resumo vazio, mantendo log completo")
                if os.path.exists(summary_path):
                    os.remove(summary_path)
        else:
            log("⚠️  Arquivo de resumo não foi criado, mantendo log completo")
    except Exception as e:
        log(f"❌ Erro ao salvar/resumir log: {e}", level="ERROR")
        import traceback
        traceback.print_exc()


def package_and_list_files(
    repo_id: str,
    commit_id: str,
    build_id: str,
    project_name: str,
    branch_name: str,
    branch_files_path: str,
    exec_id: str
) -> None:
    """
    Empacota arquivos do commit e lista arquivos da branch.
    
    Args:
        repo_id: ID do repositório
        commit_id: ID do commit
        build_id: ID do build
        project_name: Nome do projeto
        branch_name: Nome da branch
        branch_files_path: Caminho para salvar lista de arquivos da branch
        exec_id: ID da execução
    """
    try:
        log("\n📦 Empacotando arquivos modificados no commit...")
        package_commit_files(repo_id, commit_id, build_id, project_name, exec_id)
        log("✅ Arquivos do commit empacotados")
    except Exception as e:
        log(f"❌ Erro ao empacotar arquivos: {e}", level="ERROR")
        import traceback
        traceback.print_exc()
    
    try:
        log("\n📂 Buscando lista de arquivos da branch...")
        log(f"   Branch: '{branch_name}'")
        log(f"   Project: {project_name}")
        log(f"   Repo ID: {repo_id}")
        
        files_list = list_branch_files(project_name, repo_id, branch_name, commit_id)
        log(f"[INFO] Total de arquivos obtidos: {len(files_list)}")
        
        with open(branch_files_path, 'w', encoding='utf-8') as f:
            for file_path in files_list:
                f.write(file_path + '\n')
        
        if files_list:
            log(f"✅ Lista de {len(files_list)} arquivos da branch salva em {branch_files_path}")
        else:
            log(f"⚠️  Nenhum arquivo retornado da branch '{branch_name}'")
    except Exception as e:
        log(f"❌ Erro ao buscar/salvar lista de arquivos da branch: {e}", level="ERROR")
        import traceback
        traceback.print_exc()


def generate_and_send_prompt(
    exec_id: str,
    prompts_dir: str,
    log_path: str,
    branch_files_path: str
) -> Dict[str, Any]:
    """
    Gera prompt a partir do template e envia para a IA.
    
    Args:
        exec_id: ID da execução
        prompts_dir: Diretório de prompts
        log_path: Caminho do arquivo de log
        branch_files_path: Caminho do arquivo com lista de arquivos da branch
    
    Returns:
        dict: Resultado da IA (ai_result)
    """
    try:
        log("\n📝 Gerando prompt para LLM...")
        
        template_path = os.path.join(prompts_dir, 'prompt_exemplo1.txt')
        prompt_out_path = os.path.join(prompts_dir, f"{exec_id}_prompt_llm.txt")
        
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template prompt_exemplo1.txt não encontrado em {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()
        
        # Ler log e lista de arquivos
        log_content = ''
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as f:
                log_content = f.read()
        
        files_list_content = ''
        if os.path.exists(branch_files_path):
            with open(branch_files_path, 'r', encoding='utf-8') as f:
                files_list_content = f.read()
        
        # Preencher template
        prompt_content = template.replace('[COLE O TRECHO DO LOG AQUI]', log_content.strip())
        prompt_content = prompt_content.replace('[COLE A LISTA DE ARQUIVOS AQUI]', files_list_content.strip())
        
        # Salvar prompt gerado
        with open(prompt_out_path, 'w', encoding='utf-8') as f:
            f.write(prompt_content)
        
        log(f"✅ Prompt gerado e salvo em {prompt_out_path}")
        
        # Enviar para IA
        ai_name = get_provider_name()
        log(f"\n[Exec {exec_id}] Iniciando envio do prompt para {ai_name}...")
        
        ai_result = send_prompt_to_ai(prompt_content, exec_id)
        response_file = save_ai_response(exec_id, ai_result, str(AI_RESPONSE_DIR))
        
        log("\n" + "="*80)
        log(f"📊 RESPOSTA DO {ai_name.upper()}")
        log("="*80)
        
        if ai_result['status'] == 'success':
            log(f"✅ Status: Sucesso")
            log(f"💾 Arquivo: {response_file}")
            
            tokens = ai_result.get('tokens_used', {})
            if tokens:
                log(f"\n📈 Uso de Tokens:")
                log(f"   • Entrada: {tokens.get('prompt_tokens', 0):,} tokens")
                log(f"   • Saída: {tokens.get('completion_tokens', 0):,} tokens")
                log(f"   • Total: {tokens.get('total_tokens', 0):,} tokens")
            
            response_text = ai_result['response']
            log(f"\n📝 Resposta Completa ({len(response_text)} caracteres):")
            log("-" * 80)
            log(response_text)
            log("-" * 80)
        else:
            log(f"❌ Status: Erro", level="ERROR")
            log(f"💾 Arquivo de erro: {response_file}", level="ERROR")
            log(f"\n🔴 Erro: {ai_result['error']}", level="ERROR")
        
        log("="*80 + "\n")
        return ai_result
        
    except Exception as e:
        log(f"❌ Erro ao gerar/enviar prompt: {e}", level="ERROR")
        import traceback
        traceback.print_exc()
        return {'status': 'error', 'error': str(e), 'response': None}


def process_second_analysis(
    ai_result: Dict[str, Any],
    exec_id: str,
    commit_id: str,
    prompts_dir: str,
    log_path: str
) -> Dict[str, Any]:
    """
    Processa segunda análise se a IA solicitou arquivos.
    
    Args:
        ai_result: Resultado da primeira análise
        exec_id: ID da execução
        commit_id: ID do commit
        prompts_dir: Diretório de prompts
        log_path: Caminho do arquivo de log
    
    Returns:
        dict: Resultado da segunda análise ou None se não foi necessária
    """
    if ai_result['status'] != 'success':
        return None
    
    response_text = ai_result['response']
    
    log("\n🔍 Verificando se LLM solicitou análise de arquivos...")
    if not check_if_files_requested(response_text):
        log("ℹ️  LLM não solicitou arquivos adicionais - análise completa")
        return None
    
    log("✅ LLM solicitou arquivos para análise detalhada")
    
    try:
        # Extrair lista de arquivos solicitados
        requested_files = extract_requested_files(response_text)
        
        log(f"📂 Arquivos solicitados: {len(requested_files)}")
        for f in requested_files:
            log(f"   - {f}")
        
        if not requested_files:
            log("⚠️  Nenhum arquivo específico foi extraído da resposta do LLM")
            return
        
        # Buscar conteúdo dos arquivos apenas do commit local
        commit_files_content = fetch_files_content(
            requested_files, exec_id, commit_id
        )
        
        # Gerar segundo prompt
        log("\n📝 Preparando segundo prompt com arquivos...")
        
        template2_path = os.path.join(prompts_dir, 'prompt_exemplo2.txt')
        prompt2_out_path = os.path.join(prompts_dir, f"{exec_id}_prompt_llm_step2.txt")
        
        if not os.path.exists(template2_path):
            raise FileNotFoundError(f"Template prompt_exemplo2.txt não encontrado em {template2_path}")
        
        with open(template2_path, 'r', encoding='utf-8') as f:
            template2 = f.read()
        
        # Ler log
        log_content = ''
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as f:
                log_content = f.read()
        else:
            log_content = "Log não disponível"
        
        # Preencher template
        prompt2_content = template2.replace('[COLE O TRECHO DO LOG AQUI]', log_content.strip())
        
        commit_content_str = '\n'.join(commit_files_content) if commit_files_content else '(Nenhum arquivo encontrado no commit)'
        
        prompt2_content = prompt2_content.replace('[COLE O CONTEÚDO DOS ARQUIVOS DO COMMIT]', commit_content_str)
        prompt2_content = prompt2_content.replace('[COLE O CONTEÚDO DOS ARQUIVOS DA BRANCH]', '')
        
        with open(prompt2_out_path, 'w', encoding='utf-8') as f:
            f.write(prompt2_content)
        
        log(f"✅ Segundo prompt salvo em {prompt2_out_path}")
        
        # Enviar segundo prompt
        ai_name = get_provider_name()
        log(f"\n🚀 Enviando segundo prompt para {ai_name}...")
        
        ai_result2 = send_prompt_to_ai(prompt2_content, f"{exec_id}_step2")
        response_file2 = save_ai_response(f"{exec_id}_step2", ai_result2, str(AI_RESPONSE_DIR))
        
        log("\n" + "="*80)
        log(f"📊 RESPOSTA DO {ai_name.upper()} - ANÁLISE DETALHADA")
        log("="*80)
        
        if ai_result2['status'] == 'success':
            log(f"✅ Status: Sucesso")
            log(f"💾 Arquivo: {response_file2}")
            
            tokens2 = ai_result2.get('tokens_used', {})
            if tokens2:
                log(f"\n📈 Uso de Tokens (Step 2):")
                log(f"   • Entrada: {tokens2.get('prompt_tokens', 0):,} tokens")
                log(f"   • Saída: {tokens2.get('completion_tokens', 0):,} tokens")
                log(f"   • Total: {tokens2.get('total_tokens', 0):,} tokens")
            
            response_text2 = ai_result2['response']
            log(f"\n📝 Análise Detalhada ({len(response_text2)} caracteres):")
            log("-" * 80)
            log(response_text2)
            log("-" * 80)
        else:
            log(f"❌ Status: Erro", level="ERROR")
            log(f"💾 Arquivo de erro: {response_file2}", level="ERROR")
            log(f"\n🔴 Erro: {ai_result2['error']}", level="ERROR")
        
        log("="*80 + "\n")
        
        # Retornar resultado da segunda análise
        return ai_result2
        
    except Exception as e:
        log(f"❌ Erro ao processar segunda análise: {e}", level="ERROR")
        import traceback
        traceback.print_exc()
        return None


def save_final_output(ai_result: Dict[str, Any], output_path: str, exec_id: str) -> None:
    """
    Salva a saída final do LLM no arquivo de output.
    
    Args:
        ai_result: Resultado da análise da IA (step 1 ou step 2)
        output_path: Caminho do arquivo de saída
        exec_id: ID da execução
    """
    try:
        # Caso 1: Sucesso - salvar resposta do LLM formatada
        if ai_result and ai_result.get('status') == 'success':
            response_text = ai_result.get('response', '')
            if response_text:
                provider = get_provider_name()
                model = ai_result.get('model', 'N/A')
                
                # Criar saída formatada com metadados
                formatted_output = f"""# 🤖 Análise de Falha de Build - AI Pipeline Analyzer

**Exec ID:** {exec_id}  
**Provider:** {provider}  
**Model:** {model}  
**Status:** ✅ Sucesso

---

{response_text}

---

## 📊 Informações Técnicas

- **Arquivo de Log:** `log_piperros/{exec_id}_log.txt`
- **Arquivo de Resposta Completa:** `ai_response/{exec_id}_{provider}_response.txt`
- **Arquivos do Commit:** `azure_files/{exec_id}_<commit_id>/`
- **Prompt Enviado:** `prompts/{exec_id}_prompt_llm.txt`

---
*Gerado automaticamente pelo AI Pipeline Analyzer*
"""
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(formatted_output)
                log(f"\n💾 SAÍDA FINAL salva em: {output_path}")
                log(f"   Tamanho: {len(formatted_output)} caracteres")
                return
            else:
                log(f"⚠️  Resposta vazia do LLM", level="WARNING")
        
        # Caso 2: Erro - propagar erro sem formatação
        if ai_result and ai_result.get('status') == 'error':
            error_msg = ai_result.get('error', 'Erro desconhecido')
            
            # Salvar erro bruto no arquivo
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"ERROR: {error_msg}")
            
            log(f"\n❌ ERRO: {error_msg}", level="ERROR")
            
            # Propagar o erro para o chamador
            raise Exception(error_msg)
        
        # Caso 3: Sem resultado - propagar erro
        error_msg = "No AI response available"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"ERROR: {error_msg}")
        
        log(f"\n❌ ERRO: {error_msg}", level="ERROR")
        raise Exception(error_msg)
        
    except Exception as e:
        log(f"❌ Erro ao salvar output final: {e}", level="ERROR")
        import traceback
        traceback.print_exc()


def process_failed_build(webhook_data: Dict[str, Any], control_file_path: str, base_dir: str) -> str:
    """
    Processa um webhook de build falhado (workflow completo).
    
    Args:
        webhook_data: Dados extraídos do webhook
        control_file_path: Caminho do arquivo de controle de exec_id
        base_dir: Diretório base do projeto
    
    Returns:
        str: ID da execução (exec_id)
    """
    # 1. Gerar exec_id
    exec_id = generate_exec_id(control_file_path)
    set_current_exec_id(exec_id)
    
    log("\n" + "="*80)
    log("🔔 WEBHOOK RECEBIDO - BUILD FAILED")
    log("="*80)
    log(f"📋 Build ID: {webhook_data['build_id']}")
    log(f"📋 Build Number: {webhook_data['build_number']}")
    log(f"📋 Project: {webhook_data['project_name']}")
    log(f"ID controlador da execução: {exec_id}")
    
    # 2. Setup diretórios
    paths = setup_directories(exec_id, base_dir)
    
    # 3. Buscar log da falha
    error_log = fetch_failed_build_log(webhook_data['project_name'], webhook_data['build_id'])
    
    # 4. Salvar e resumir log
    save_and_summarize_log(error_log, paths['log_path'])
    
    # 5. Empacotar arquivos e listar branch
    package_and_list_files(
        webhook_data['repo_id'],
        webhook_data['commit_id'],
        webhook_data['build_id'],
        webhook_data['project_name'],
        webhook_data['branch_name'],
        paths['branch_files_path'],
        exec_id
    )
    
    # 6. Gerar prompt e enviar para IA (Step 1)
    ai_result_step1 = generate_and_send_prompt(
        exec_id,
        paths['prompts_dir'],
        paths['log_path'],
        paths['branch_files_path']
    )
    
    # 7. Processar segunda análise se necessário (Step 2)
    ai_result_step2 = process_second_analysis(
        ai_result_step1,
        exec_id,
        webhook_data['commit_id'],
        paths['prompts_dir'],
        paths['log_path']
    )
    
    # 8. Salvar saída final (Step 2 se existir, senão Step 1)
    final_result = ai_result_step2 if ai_result_step2 else ai_result_step1
    save_final_output(final_result, paths['output_path'], exec_id)
    
    log("\n" + "="*80)
    log("✅ PROCESSAMENTO CONCLUÍDO")
    log("="*80)
    
    return exec_id
