

import os 
import chromadb
from dotenv import load_dotenv
from chromadb.utils import embedding_functions
import google.generativeai as genai

gemini_ef = embedding_functions.GooglePalmEmbeddingFunction(
    api_key=os.getenv('GOOGLE_API_KEY'),
    model_name="models/text-embedding-004"
)

client = chromadb.PersistentClient()