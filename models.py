from sqlalchemy import create_engine, Column, DateTime, Integer, String, Float, func
from sqlalchemy.orm import sessionmaker, declarative_base
from werkzeug.security import generate_password_hash, check_password_hash

Base = declarative_base()
engine = create_engine('mysql+pymysql://root:senaisp@localhost:3306/empresa_db')
SessionLocalExemplo = sessionmaker(bind=engine)


# class UsuarioExemplo(Base):
#     __tablename__ = 'usuarios_exemplo'
#     id = Column(Integer, primary_key=True)
#     nome = Column(String, nullable=False)
#     email = Column(String, nullable=False, unique=True)
#     senha_hash = Column(String, nullable=False)
#     papel = Column(String, default='usuario')
#
#     def set_senha_hash(self, senha):
#         self.senha_hash = generate_password_hash(senha)
#
#     def check_senha_hash(self, senha):
#         return check_password_hash(self.senha_hash, senha)
#
#     def serializr(self):
#         dados = {
#             'id': self.id,
#             'nome': self.nome,
#             'email': self.email,
#             'papel': self.papel
#         }
#         return dados
#
# class NotasExemplo(Base):
#     __tablename__ = 'notas_exemplo'
#     id = Column(Integer, primary_key=True)
#     conteudo = Column(String, nullable=False)
#     # user_id = Column(Integer, ForeignKey('usuarios_exemplo.id')) # Poderia ter para associar

Base.metadata.create_all(engine)  # Cria as tabelas

class Funcionario(Base):
    __tablename__ = 'funcionarios'
    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)
    data_nascimento = Column(DateTime, nullable=False)
    cpf = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    senha = Column(String, nullable=False)
    cargo = Column(String, nullable=False)
    salario = Column(Float, nullable=False)
    criado_em = Column(DateTime, server_default=func.now())


    def set_password(self, password):
        self.senha = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.senha, password)

    def serialize(self):
        dados = {
            "nome": self.nome,
            "data_nascimento": self.data_nascimento,
            "cpf": self.cpf,
            "email": self.email,
            "senha": self.senha,
            "cargo": self.cargo,
            "salario": self.salario,
        }

        return dados