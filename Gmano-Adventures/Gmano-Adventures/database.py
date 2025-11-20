# database.py
# Gerencia o banco de dados SQLite para salvar o ranking do jogo.

import sqlite3
import datetime
import logging
import os

class DatabaseHandler:
    def __init__(self, db_name="ranking.db"):
        self.db_name = db_name
        self.create_table()

    def create_table(self):
        """ Cria a tabela 'scores' se ela ainda não existir """
        try:
            # Conecta ao banco (cria o arquivo se não existir)
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Comando SQL para criar tabela
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    date TEXT NOT NULL
                )
            """)
            
            conn.commit()
            conn.close()
            logging.info("Banco de dados inicializado com sucesso.")
            
        except sqlite3.Error as e:
            logging.error(f"Erro ao criar banco de dados: {e}")

    def save_score(self, name, score):
        """ Salva a pontuação do jogador """
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Pega data e hora atual (ex: 2023-11-20 15:30)
            current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            
            # Inserção segura (evita SQL Injection)
            cursor.execute("INSERT INTO scores (name, score, date) VALUES (?, ?, ?)", (name, score, current_date))
            
            conn.commit()
            conn.close()
            logging.info(f"Score salvo: {name} - {score}")
            
        except sqlite3.Error as e:
            logging.error(f"Erro ao salvar score: {e}")

    def get_top_scores(self, limit=5):
        """ Retorna as melhores pontuações (Top 5 padrão) """
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Seleciona ordenando do maior para o menor
            cursor.execute("SELECT name, score, date FROM scores ORDER BY score DESC LIMIT ?", (limit,))
            
            data = cursor.fetchall()
            conn.close()
            return data # Retorna uma lista de tuplas: [('Gemano', 1000, '2023...'), ...]
            
        except sqlite3.Error as e:
            logging.error(f"Erro ao buscar ranking: {e}")
            return []