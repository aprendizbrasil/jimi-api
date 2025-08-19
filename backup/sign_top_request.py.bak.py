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
    query = []
    if SIGN_METHOD_MD5 == sign_method:
        query.append(seccode)
    
    for key in keys:
        value = params.get(key)
        # Assumindo que StringUtils.areNotEmpty verifica se a chave e o valor não são vazios
        if key and value:
            query.append(str(key))
            query.append(str(value))

    query_string = "".join(query)

    # 3: Usa MD5/HMAC para criptografar
    bytes_data = None
    if SIGN_METHOD_HMAC == sign_method:
        bytes_data = encrypt_hmac(query_string, seccode)
    else:
        query_string = query_string + seccode
        bytes_data = encrypt_md5(query_string)

    # 4: Converte binário para hexadecimal em maiúsculas
    final_sign = byte2hex(bytes_data)

    print(f"String final: {query_string}")
    print(f"Antes converção p/ HEX: {bytes_data}")
    print(f"Assinatura final: {final_sign}")

    return final_sign

# Exemplo de uso com base no exemplo fornecido na documentação
# Parâmetros de exemplo (os parâmetros "sign" e "byte type" não são incluídos)
example_params = {
    'app_key': '8fb345b8693ccd00d5bffb847e8118fe339a22a4105b6558',
    'expires_in': '7200',
    'format': 'json',
    'method': 'jimi.oauth.token.get',
    'sign_method': 'md5',
    'timestamp': '2025-08-06 22:35:20',
    'user_id': 'dwith@dwith.com.br',
    'user_pwd_md5': '46cc468df60c961d8da2326337c7aa58',
    'v': '1.0'
}

# Seu appSecrect
appSecrect_example = 'cd8d46131a7c465181ee711f8d2a8b0e'

# Gera a assinatura
try:
    signature = sign_top_request(example_params, appSecrect_example, SIGN_METHOD_MD5)
    print(f"Assinatura gerada: {signature}")
    # A string final deveria ser 'h9lri085eachcz4sn7gwnkh6j0jt0yz4bar2foo1foo_bar3foobar4h9lri085eachcz4sn7gwnkh6j0jt0yz4'
    # md5(h9lri085eachcz4sn7gwnkh6j0jt0yz4bar2foo1foo_bar3foobar4h9lri085eachcz4sn7gwnkh6j0jt0yz4)
    # Note que o exemplo da documentação não inclui os parâmetros comuns na string, mas o código Java os inclui
    # A implementação aqui segue a lógica do código Java fornecido.
    
    # Para se adequar exatamente à documentação, a string a ser assinada seria:
    # md5(appSecrect + bar2foo1foo_bar3foobar4 + appSecrect)
    #
    # Isso seria uma implementação ligeiramente diferente da signTopRequest
    # (a implementação atual se baseia no código Java fornecido, que inclui todos os parâmetros)
    
except IOError as e:
    print(e)



# example_params = {
#     'foo': '1',
#     'bar': '2',
#     'foo_bar': '3',
#     'foobar': '4',
#     'method': 'jimi.oauth.token.get',
#     'timestamp': '2023-01-01 12:00:00',
#     'app_key': 'your_app_key',
#     'sign_method': 'md5',
#     'v': '1.0',
#     'format': 'json',
# }