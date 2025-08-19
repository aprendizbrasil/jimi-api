import requests
import json
from urllib.parse import urlencode

def send_jimi_api_request(base_url, params):
    """
    Envia uma requisição POST para a API Jimi.

    Args:
        base_url (str): A URL base da API.
        params (dict): Um dicionário de parâmetros para a requisição,
                       já incluindo o 'sign' e outros tratamentos.

    Returns:
        dict: A resposta JSON da API.
    """
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json'
    }
    
    # Converte o dicionário de parâmetros para uma string codificada em URL
    encoded_params = urlencode(params)

    try:
        response = requests.post(base_url, headers=headers, data=encoded_params)
        response.raise_for_status()  # Levanta um erro para códigos de status HTTP ruins (4xx ou 5xx)
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao enviar requisição para a API: {e}")
        # Tenta retornar o JSON de erro se disponível, caso contrário, uma mensagem genérica
        try:
            return {"code": -1, "message": f"Erro na requisição: {e}", "api_response": response.json()}
        except:
            return {"code": -1, "message": f"Erro na requisição: {e}"}
    except json.JSONDecodeError as e:
        print(f"Erro ao decodificar JSON da resposta da API: {e}")
        return {"code": -1, "message": f"Resposta inválida da API: {e}"}

def build_curl_command(base_url, params):
    """
    Constrói o comando curl equivalente à requisição POST.

    Args:
        base_url (str): A URL base da API.
        params (dict): Um dicionário de parâmetros para a requisição.

    Returns:
        str: A string do comando curl.
    """
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json'
    }
    
    curl_command = f"curl -X POST '{base_url}'"
    
    # Adiciona headers
    for key, value in headers.items():
        curl_command += f" -H '{key}: {value}'"
    
    # Converte o dicionário de parâmetros para uma string codificada em URL
    encoded_params = urlencode(params)
    
    # Adiciona o corpo da requisição como dados de formulário
    # Para garantir que as aspas duplas dentro do JSON sejam escapadas corretamente para o shell
    # Não é JSON, então não precisa de json.dumps, apenas urlencode
    curl_command += f" -d \"{encoded_params}\""
    
    return curl_command

if __name__ == '__main__':
    # Exemplo de uso (para testes internos, se necessário)
    # Estes parâmetros devem vir do frontend, já processados
    example_base_url = 'http://open.10000track.com/route/rest'
    example_params = {
        'app_key': '8FB345B8693CCD00D5BFFB847E8118FE339A22A4105B6558', # Exemplo em maiúsculas
        'expires_in': '7200',
        'format': 'json',
        'method': 'jimi.oauth.token.get',
        'sign_method': 'md5',
        'timestamp': '2025-08-06 22:35:20',
        'user_id': 'dwith@dwith.com.br',
        'user_pwd_md5': '46CC468DF60C961D8DA2326337C7AA58', # Exemplo em maiúsculas
        'v': '1.0',
        'sign': '2690B17016C4CD6222D7A41C64C74940' # Exemplo de sign calculado
    }

    print("Testando send_jimi_api_request...")
    response_data = send_jimi_api_request(example_base_url, example_params)
    print("Resposta da API:", response_data)
