import sqlite3
import os
from flask import Flask, jsonify, request, render_template
from datetime import datetime
from werkzeug.utils import secure_filename

# 1. CRIAÇÃO DO APP
app = Flask(__name__)
DB_NAME = "bar_ranking.db"

# Configuração de Upload
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 2. BANCO DE DADOS
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabelas Básicas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            avatar TEXT DEFAULT '🍺'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            volume_ml INTEGER,
            data_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes (id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS anuncios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            titulo TEXT,
            conteudo TEXT NOT NULL,
            duracao INTEGER DEFAULT 10,
            cor_fundo TEXT DEFAULT '#222'
        )
    ''')
    
    # --- MIGRAÇÃO AUTOMÁTICA ---
    try:
        cursor.execute("ALTER TABLE anuncios ADD COLUMN titulo_tv TEXT")
    except sqlite3.OperationalError:
        pass 

    conn.commit()
    conn.close()

init_db()

# 3. ROTAS DE TELA

@app.route('/')
def caixa():
    return render_template('caixa.html')

@app.route('/tv')
def tv_ranking():
    return render_template('tv_ranking.html')

@app.route('/admin/anuncios')
def admin_anuncios():
    return render_template('admin_anuncios.html')

# 4. API (DADOS)

# --- UPLOAD ---
@app.route('/api/upload', methods=['POST'])
def upload_file():
    # CORREÇÃO 1: Quebra de linha no if
    if 'file' not in request.files:
        return jsonify({'erro': 'Erro arquivo'}), 400
        
    file = request.files['file']
    
    # CORREÇÃO 2: Quebra de linha no if
    if file.filename == '':
        return jsonify({'erro': 'Vazio'}), 400
        
    if file:
        filename = secure_filename(file.filename)
        # Adiciona data/hora para evitar nomes duplicados
        novo_nome = datetime.now().strftime("%Y%m%d%H%M%S_") + filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], novo_nome))
        return jsonify({'url': f'/{UPLOAD_FOLDER}/{novo_nome}'}), 200

# --- ANÚNCIOS ---
@app.route('/api/anuncios', methods=['GET'])
def listar_anuncios():
    conn = get_db_connection()
    anuncios = conn.execute('SELECT * FROM anuncios').fetchall()
    conn.close()
    return jsonify([dict(row) for row in anuncios])

@app.route('/api/anuncios', methods=['POST'])
def criar_anuncio():
    dados = request.get_json()
    # CORREÇÃO 3: Quebra de linha no if
    if not dados.get('conteudo'):
        return jsonify({'erro': 'Conteúdo vazio'}), 400
    
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO anuncios (tipo, titulo, titulo_tv, conteudo, duracao, cor_fundo)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        dados['tipo'], 
        dados.get('titulo', 'Anúncio'), 
        dados.get('titulo_tv', ''), 
        dados['conteudo'], 
        dados.get('duracao', 10), 
        dados.get('cor_fundo', '#222')
    ))
    conn.commit()
    conn.close()
    return jsonify({'mensagem': 'Criado!'}), 201

@app.route('/api/anuncios/<int:id_anuncio>', methods=['DELETE'])
def deletar_anuncio(id_anuncio):
    conn = get_db_connection()
    conn.execute('DELETE FROM anuncios WHERE id = ?', (id_anuncio,))
    conn.commit()
    conn.close()
    return jsonify({'mensagem': 'Deletado'})

# --- HISTÓRICO (Últimas 12h) ---
@app.route('/api/historico/<int:cliente_id>')
def get_historico(cliente_id):
    conn = get_db_connection()
    q = """
        SELECT volume_ml, COUNT(*) as qtd
        FROM vendas 
        WHERE cliente_id = ? 
          AND data_hora > datetime('now', '-12 hours')
        GROUP BY volume_ml
        ORDER BY volume_ml ASC
    """
    res = conn.execute(q, (cliente_id,)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in res])

# --- CLIENTES ---
@app.route('/api/clientes', methods=['GET', 'POST'])
def handle_clientes():
    conn = get_db_connection()
    
    if request.method == 'POST':
        nome = request.get_json().get('nome')
        # CORREÇÃO 4: Quebra de linha no if
        if not nome:
            return jsonify({"erro": "Nome obrigatório"}), 400
            
        conn.execute("INSERT INTO clientes (nome) VALUES (?)", (nome,))
        conn.commit()
        conn.close()
        return jsonify({'mensagem': 'Cliente criado'}), 201
        
    res = conn.execute('SELECT * FROM clientes ORDER BY nome').fetchall()
    conn.close()
    return jsonify([dict(r) for r in res])

@app.route('/api/clientes/<int:id>', methods=['DELETE'])
def del_cliente(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM vendas WHERE cliente_id = ?", (id,))
    conn.execute("DELETE FROM clientes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({'mensagem': 'Cliente deletado'})

# --- VENDAS E RANKING ---
@app.route('/registrar-venda', methods=['POST'])
def reg_venda():
    d = request.get_json()
    conn = get_db_connection()
    conn.execute('INSERT INTO vendas (cliente_id, volume_ml) VALUES (?, ?)', (d['cliente_id'], d['ml']))
    conn.commit()
    conn.close()
    return jsonify({'mensagem': 'Venda registrada!'}) 

@app.route('/remover-venda', methods=['POST'])
def rem_venda():
    d = request.get_json()
    conn = get_db_connection()
    v = conn.execute("""
        SELECT id FROM vendas 
        WHERE cliente_id = ? AND volume_ml = ? AND data_hora > datetime('now', '-12 hours') 
        ORDER BY id DESC LIMIT 1
    """, (d['cliente_id'], d['ml'])).fetchone()
    
    if v:
        conn.execute("DELETE FROM vendas WHERE id = ?", (v['id'],))
        conn.commit()
        conn.close()
        return jsonify({'mensagem': f"Removido {d['ml']}ml"}), 200
    
    conn.close()
    return jsonify({'mensagem': 'Venda não encontrada (últimas 12h)'}), 404

@app.route('/api/ranking')
def ranking():
    conn = get_db_connection()
    q = """
        SELECT c.nome, c.avatar, SUM(v.volume_ml) as total_bebido
        FROM vendas v
        JOIN clientes c ON v.cliente_id = c.id
        WHERE date(v.data_hora, 'localtime') = date('now', 'localtime') 
        GROUP BY c.id
        ORDER BY total_bebido DESC
        LIMIT 10
    """
    res = conn.execute(q).fetchall()
    conn.close()
    
    lista = []
    for i, r in enumerate(res):
        lista.append({
            'posicao': i+1, 
            'nome': r['nome'], 
            'total_ml': r['total_bebido'],
            'avatar': r['avatar']
        })
    return jsonify(lista)

if __name__ == '__main__':
    app.run(debug=True, port=5000)