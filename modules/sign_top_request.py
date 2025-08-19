import hashlib
import hmac
import base64
from collections import OrderedDict

# Defina as constantes usadas no código Java
CHARSET_UTF8 = 'utf-8'
SIGN_METHOD_MD5 = 'md5'
SIGN_METHOD_HMAC = 'hmac'

def encrypt_hmac(data, seccode):
    """
    Criptografa os dados usando HMAC-MD5.
    """
    try:
        seccode_bytes = seccode.encode(CHARSET_UTF8)
        data_bytes = data.encode(CHARSET_UTF8)
        mac = hmac.new(seccode_bytes, data_bytes, hashlib.md5)
        return mac.digest()
    except Exception as e:
        raise IOError(f"Erro ao criptografar com HMAC: {e}")

def encrypt_md5(data):
    """
    Criptografa os dados usando MD5.
    """
    try:
        data_bytes = data.encode(CHARSET_UTF8)
        md5_hash = hashlib.md5(data_bytes)
        return md5_hash.digest()
    except Exception as e:
        raise IOError(f"Erro ao criptografar com MD5: {e}")

def byte2hex(bytes_data):
    """
    Converte bytes para uma string hexadecimal em maiúsculas.
    """
    return ''.join([f'{b:02X}' for b in bytes_data])

def sign_top_request(params, seccode, sign_method):
    """
    1. Ordenar as chaves dos parâmetros em ordem alfabética.
    2. Concatenar o appSecrect e os pares chave-valor.
    3. Criptografar a string resultante com MD5 ou HMAC.
    4. Converter o resultado para hexadecimal em maiúsculas.
    """
    # 1: Ordena as chaves do parâmetro
    keys = sorted(params.keys())
    
    # 2: Concatena todos os nomes e valores dos parâmetros
    query_parts = []
    for key in keys:
        value = params.get(key)
        if key and value:
            query_parts.append(str(key))
            query_parts.append(str(value))
    
    # Esta é a query_string que a API espera, sem o app_secret
    query_string_for_api = "".join(query_parts)

    # 3: Usa MD5/HMAC para criptografar
    bytes_data = None
    string_to_sign = ""
    if SIGN_METHOD_HMAC == sign_method:
        # Para HMAC, a string a ser assinada é apenas a query_string
        string_to_sign = query_string_for_api
        bytes_data = encrypt_hmac(string_to_sign, seccode)
    else:
        # Para MD5, a string a ser assinada é seccode + query_string + seccode
        string_to_sign = seccode + query_string_for_api + seccode
        bytes_data = encrypt_md5(string_to_sign)

    # 4: Converte binário para hexadecimal em maiúsculas
    final_sign = byte2hex(bytes_data)

    # Retorna a assinatura, a query_string para a API e a string usada para assinar
    return final_sign, query_string_for_api, string_to_sign
