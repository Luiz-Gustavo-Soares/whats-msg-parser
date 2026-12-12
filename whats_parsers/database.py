import sqlite3

DB_PATH = "caronas.db"


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def criar_tabelas():
    with conectar() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                whatsapp_message_hash TEXT UNIQUE,
                grupo_name TEXT,
                remetente TEXT,
                data_envio TEXT NOT NULL,
                hora_envio TEXT NOT NULL,
                conteudo_original TEXT NOT NULL,
                mensagem_relevante INTEGER NOT NULL,
                tipo_mensagem TEXT NOT NULL,
                informacoes_ambiguas TEXT DEFAULT '[]'
            );

            CREATE TABLE IF NOT EXISTS caronas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mensagem_id INTEGER NOT NULL,
                numero INTEGER NOT NULL,
                vagas INTEGER,
                observacoes TEXT DEFAULT '[]',

                FOREIGN KEY (mensagem_id)
                    REFERENCES mensagens(id)
                    ON DELETE CASCADE,

                UNIQUE(mensagem_id, numero)
            );

            CREATE TABLE IF NOT EXISTS trechos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                carona_id INTEGER NOT NULL,
                ordem INTEGER NOT NULL,
                cidade_partida TEXT,
                cidade_destino TEXT,
                data_viagem TEXT,
                hora_viagem TEXT,

                FOREIGN KEY (carona_id)
                    REFERENCES caronas(id)
                    ON DELETE CASCADE,

                UNIQUE(carona_id, ordem)
            );
        """)


if __name__ == "__main__":
    criar_tabelas()
