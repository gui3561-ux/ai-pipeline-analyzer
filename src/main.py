import os
from flask import Flask, request, jsonify
from .tools.webhook_parser import is_failed_build, extract_webhook_data
from .tools.workflow_manager import process_failed_build
from .tools.logging_helper import log

app = Flask(__name__)


@app.route('/webhook', methods=['POST'])
def handle_webhook():
    if request.method == 'POST':
        data = request.json
        
        if is_failed_build(data):
            webhook_data = extract_webhook_data(data)
            control_file = os.path.abspath(os.path.join(os.path.dirname(__file__), 'id_control.txt'))
            base_dir = os.path.dirname(__file__)
            exec_id = process_failed_build(webhook_data, control_file, base_dir)
            
            # Ler o arquivo de output gerado
            out_dir = os.path.abspath(os.path.join(base_dir, '..', 'out'))
            output_file = os.path.join(out_dir, f"{exec_id}_output.txt")
            
            if os.path.exists(output_file):
                with open(output_file, 'r', encoding='utf-8') as f:
                    output_content = f.read()
                
                return jsonify({
                    'status': 'success',
                    'message': 'Webhook received and processed',
                    'exec_id': exec_id,
                    'output': output_content,
                    'build_id': webhook_data['build_id'],
                    'project': webhook_data['project_name']
                }), 200
            else:
                # Arquivo não encontrado - aguardar um pouco e tentar novamente
                import time
                time.sleep(2)
                
                if os.path.exists(output_file):
                    with open(output_file, 'r', encoding='utf-8') as f:
                        output_content = f.read()
                    
                    return jsonify({
                        'status': 'success',
                        'message': 'Webhook received and processed',
                        'exec_id': exec_id,
                        'output': output_content,
                        'build_id': webhook_data['build_id'],
                        'project': webhook_data['project_name']
                    }), 200
                else:
                    return jsonify({
                        'status': 'error',
                        'message': 'Output file not found after processing',
                        'exec_id': exec_id,
                        'build_id': webhook_data['build_id'],
                        'project': webhook_data['project_name'],
                        'expected_file': output_file
                    }), 500
        else:
            return jsonify({'status': 'ignored', 'message': 'Event was not a failed build completion'}), 200
            
    return jsonify({'status': 'error', 'message': 'Unsupported method'}), 405


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8000, debug=True)