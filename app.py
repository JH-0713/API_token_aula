from flask import Flask, jsonify, request, json
from sqlalchemy import select
from models import SessionLocalExemplo,  Funcionario #,NotasExemplo,UsuarioExemplo
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required, JWTManager
from functools import wraps

app = Flask(__name__)

# definir a SENHA, em produção colocar em local seguro
app.config["JWT_SECRET_KEY"] = 'geraldo_mal123'
jwt = JWTManager(app)


# def admin_required(fn):
#     @wraps(fn)
#     def wrapper(*args, **kwargs):
#         current_user = get_jwt_identity()
#         print(f"User: {current_user}")
#         db = SessionLocalExemplo()
#         try:
#             sql = select(UsuarioExemplo).where(UsuarioExemplo.email == current_user)
#             sql_result = db.execute(sql).scalar()
#             print('Usuario:', sql_result)
#             if sql_result and sql_result.papel == 'admin':
#                 return fn(*args, **kwargs)
#             dado = {
#                 "msg": "Acesso negado: Requer privilégio de administrador",
#             }
#             return jsonify(dado), 403
#         except Exception as e:
#             print(e)
#         finally:
#             db.close()
#
#     return wrapper


@app.route('/cadastro_funcionario', methods=['POST'])
def cadastro():
    dados = request.get_json()
    nome = dados.get('form-nome')
    data_nasc = dados.get('form-data-nasc')
    cpf = dados.get('form-cpf')
    email = dados.get('form-email')
    senha = dados.get('form-senha')
    cargo = dados.get('form-cargo')
    salario = float(dados.get('form-salario'))
    
    if not nome or not email or not senha or not cpf or not salario or not data_nasc or not cargo:
        return jsonify({"msg": "Nome de usuário, email e senha são obrigatórios"}), 400

    db = SessionLocalExemplo()
    try:
        # Verificar se o usuário já existe
        user_check = select(Funcionario).where(Funcionario.email == email)
        usuario_existente = db.execute(user_check).scalar()

        if usuario_existente:
            jsonify({"msg":"Usuário já existe"})
        else:
            funcionario = Funcionario(nome=nome, data_nascimento=data_nasc,
                                      cpf=cpf, email=email, cargo=cargo, salario=salario)
            funcionario.set_password(senha)
            db.add(funcionario)
            db.commit()
            db.close()
    except Exception as e:
        db.rollback()
        return jsonify({"msg": f"Erro ao registrar usuário: {str(e)}"}), 500
    finally:
        db.close()


@app.route('/login', methods=['POST'])
def login():
    db = SessionLocalExemplo()
    try:
        print(f"inicio_login")
        dados_entrada = request.get_json()
        email = dados_entrada.get('email')
        senha = dados_entrada.get('senha_hash')
        print(f"{dados_entrada}")
        sql = select(Funcionario).where(Funcionario.email == email)
        sql_result = db.execute(sql).scalar()

        if sql_result and sql_result.check_password(senha):
            access_token = create_access_token(identity=str(sql_result.email))
            dado = {
                'access_token': access_token
            }
            return jsonify(dado), 200

        dado = {
            "msg": "Credenciais invalidas"
        }
        return jsonify(dado), 401
    except Exception as e:
        return jsonify({"msg": str(e)}), 400
    finally:
        db.close()

# @app.route('/notas_exemplo', methods=['POST'])
# @jwt_required()
# def criar_nota_exemplo():
#     data = request.get_json()
#     conteudo = data.get('conteudo')
#
#     if not conteudo:
#         return jsonify({"msg": "Conteúdo da nota é obrigatório"}), 400
#
#     db = SessionLocalExemplo()
#     try:
#         nova_nota = NotasExemplo(conteudo=conteudo)
#         # Se quisesse associar ao usuário: nova_nota.user_id = current_user_id
#         db.add(nova_nota)
#         db.commit()
#         nota_id = nova_nota.id
#         return jsonify({"msg": "Nota criada", "nota_id": nota_id}), 201
#     except Exception as e:
#         db.rollback()
#         return jsonify({"msg": f"Erro ao criar nota: {str(e)}"}), 500
#     finally:
#         db.close()
#
#
# @app.route('/notas_exemplo', methods=['GET'])
# def listar_notas_exemplo():
#     db = SessionLocalExemplo()
#     try:
#         stmt = select(NotasExemplo)
#         notas_result = db.execute(stmt).scalars().all()  # .scalars().all() para obter uma lista de objetos
#         notas_list = [{"id": nota.id, "conteudo": nota.conteudo} for nota in notas_result]
#         return jsonify(notas_list)
#     finally:
#         db.close()

@app.route('/funcionarios', methods=['GET'])
def listar_funcionarios():
    db = SessionLocalExemplo()
    try:
        f1 = select(Funcionario)
        funcio_ = db.execute(f1).scalars()
        list_funcionarios = []
        for u1 in funcio_:
            list_funcionarios.append(u1.serialize())

        print(f"fun:{funcio_}")
        return jsonify({"funcionario": list_funcionarios }), 200
    finally:
        db.close()

@app.route('/funcionario_email', methods=['GET'])
def get_funcio_email():
    db = SessionLocalExemplo()
    try:
        dados = request.get_json()
        user_email = select(Funcionario).where(Funcionario.email == dados['email'])
        user_email = db.execute(user_email).scalars().one_or_none()
        return jsonify({"funcionario":user_email}), 200
    except Exception as e:
        return jsonify({"msg": str(e)}), 400
    finally:
        db.close()

@app.route('/cadastrar_funcionario', methods=['POST'])
def cadastrar():
    db = SessionLocalExemplo()
    try:
        dados = request.get_json()
        funcionario = Funcionario(nome=dados['nome'], data_nascimento=dados['data_nascimento'],
                                  cpf=dados['cpf'], email=dados['email'], cargo=dados['cargo'], salario=float(dados['salario']))
        funcionario.set_password(dados['senha'])
        db.add(funcionario)
        db.commit()
        db.close()
        jsonify({"funcionario": funcionario.nome,
                        "Status": "Cadastrado com sucesso"}), 200
    except Exception as e:
        print('Flamingo:',e)
        db.rollback()
        return jsonify({"msg error": str(e)}), 400
    finally:
        db.close()

if __name__ == '__main__':
    app.run(debug=True, port=5001, host='0.0.0.0')  # Rodar em uma porta diferente da API principal
