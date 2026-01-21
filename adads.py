import chromadb
import sys

print(f"Versão do Python: {sys.version}")
print(f"Versão do ChromaDB: {chromadb.__version__}")

try:
    client = chromadb.PersistentClient(path="./meu_db_teste")
    print("✅ SUCESSO! O PersistentClient foi criado.")
except AttributeError:
    print("❌ ERRO: Sua versão do ChromaDB ainda é antiga e não possui PersistentClient.")
except Exception as e:
    print(f"❌ Ocorreu um erro diferente: {e}")