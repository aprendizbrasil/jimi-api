from flask import Flask, render_template, request, jsonify
import sys
import os
import json

# Adiciona o diretório 'modules' ao sys.path para que o Python possa encontrar sign_top_request
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from sign_top_request import sign_top_request, SIGN_METHOD_MD5, encrypt_md5, byte2hex
from modules.send_request import send_jimi_api_request, build_curl_command # Importa as novas funções

app = Flask(__name__, template_folder='templates')

# Seu appSecrect (usando o exemplo do sign_top_request.py)
# APP_SECRET = 'cd8d46131a7c465181ee711f8d2a8b0e' # Removido, agora será recebido do frontend

def load_settings():
    try:
        with open('settings.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

@app.route('/')
def index():
    settings = load_settings()
    return render_template('index.html', settings=settings)

@app.route('/calculate_sign', methods=['POST'])
def calculate_sign():
    try:
        data = request.get_json()
        # print(f"Dados recebidos do frontend: {data}") # Removido print de depuração
        if not data:
            return jsonify({"code": 400, "message": "Nenhum dado JSON fornecido"}), 400

        # Os parâmetros recebidos do frontend
        params_from_form = data

        # 1. Garantir que o parâmetro 'app_key' seja passado para letras maiúsculas
        if 'app_key' in params_from_form and params_from_form['app_key'] is not None:
            params_from_form['app_key'] = params_from_form['app_key'].upper()

        # 2. Preencher o parâmetro 'user_pwd_md5' com o hash md5 do valor
        if 'user_pwd_md5' in params_from_form and params_from_form['user_pwd_md5'] is not None:
            # Criptografa o valor e converte para hexadecimal
            md5_hashed_pwd = byte2hex(encrypt_md5(params_from_form['user_pwd_md5']))
            
            # Verifica o estado do toggle para aplicar maiúsculas ou minúsculas
            user_pwd_md5_case_toggle = data.get('user_pwd_md5_case_toggle', True) # Default para True (maiúsculas)
            if user_pwd_md5_case_toggle:
                params_from_form['user_pwd_md5'] = md5_hashed_pwd.upper()
            else:
                params_from_form['user_pwd_md5'] = md5_hashed_pwd.lower()

        # Obtém o app_secret do frontend
        app_secret = data.get('app_secret')
        if not app_secret:
            return jsonify({"code": 400, "message": "APP_SECRET não fornecido"}), 400

        # Cria uma cópia dos parâmetros para o cálculo do sign, excluindo os parâmetros de controle da interface
        params_for_sign = params_from_form.copy()
        params_for_sign.pop('app_secret', None) # Remove app_secret
        params_for_sign.pop('user_pwd_md5_case_toggle', None) # Remove user_pwd_md5_case_toggle

        # Calcula o sign
        # O sign_top_request espera um dicionário de parâmetros
        signature, query_string_value, string_to_sign = sign_top_request(params_for_sign, app_secret, SIGN_METHOD_MD5) # Usa o app_secret do frontend e os parâmetros filtrados

        # Adiciona o sign e a query_string aos parâmetros originais para retornar ao frontend
        params_from_form['sign'] = signature
        params_from_form['query_string'] = query_string_value # Adiciona a query_string
        params_from_form['string_to_sign'] = string_to_sign # Adiciona a string_to_sign

        return jsonify({
            "code": 0,
            "message": "success",
            "prepared_params": params_from_form
        }), 200

    except Exception as e:
        print(f"Erro no backend (calculate_sign): {e}")
        return jsonify({"code": 500, "message": f"Erro interno do servidor: {str(e)}"}), 500

@app.route('/send_api_request', methods=['POST'])
def send_api_request():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"code": 400, "message": "Nenhum dado JSON fornecido"}), 400

        base_url = data.get('base_url')
        params = data.get('params')

        if not base_url or not params:
            return jsonify({"code": 400, "message": "base_url ou params ausentes"}), 400

        # Constrói o comando curl
        curl_command = build_curl_command(base_url, params)
        print(f"Comando cURL gerado: {curl_command}") # Imprime no terminal do Flask

        api_response = send_jimi_api_request(base_url, params)
        
        # Adiciona o comando curl à resposta da API antes de enviá-la ao frontend
        # Se api_response já for um dicionário, adiciona a chave. Caso contrário, cria um novo.
        # Retorna a resposta da API e o comando curl como chaves separadas
        return jsonify({
            "api_response": api_response,
            "curl_command": curl_command
        }), 200

    except Exception as e:
        print(f"Erro no backend (send_api_request): {e}")
        return jsonify({"code": 500, "message": f"Erro interno do servidor: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
