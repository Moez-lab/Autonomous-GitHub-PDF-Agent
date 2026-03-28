import os
from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone
from utils.config import config
from pathlib import Path

api_key = os.environ.get("PINECONE_API_KEY")
pc = Pinecone(api_key=api_key)

INDEX_NAME = config['pinecone']['index_name']

current_file = Path(__file__).resolve()


def get_pinecone_db():
    """Connects to Pinecone and uploads the PDF ONLY if the index is empty."""
    embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    output_dimensionality=768  # Crucial! Keeps it compatible with your Pinecone index\
    
    )
    
    # Connect to the specific index
    index = pc.Index(INDEX_NAME)
    stats = index.describe_index_stats()
    
    # If the index has 0 vectors, we need to upload the PDF!
    if stats.total_vector_count == 0:
        print("🚀 Pinecone index is empty! Uploading company_policy.pdf...")
        
        project_root = current_file.parent.parent.parent
        pdf_path = project_root / "data" / config['PDF']['pdf1']
        if not os.path.exists(pdf_path):
            print("❌ Error: company_policy.pdf not found in data folder.")
            return None
            
        loader = PyPDFLoader(pdf_path)
        pages = loader.load_and_split()
        
        # This physically uploads the data to your cloud database!
        vectorstore = PineconeVectorStore.from_documents(
            pages, 
            embeddings, 
            index_name=INDEX_NAME
        )
        print("✅ PDF successfully uploaded to Pinecone!")
        return vectorstore
        
    else:
        # If data is already there, just connect to it instantly!
        print(f"⚡ Connected to Pinecone. Found {stats.total_vector_count} vectors ready for search.")
        return PineconeVectorStore(index_name=INDEX_NAME, embedding=embeddings)

@tool
def search_company_knowledge(query: str) -> str:
    """
    Searches the internal company knowledge base (Pinecone Vector DB).
    Use this tool ONLY when the user asks a question about company policies, 
    rules, manuals, or internal data.
    """
    print(f"\n🔍 Searching Pinecone Cloud for: {query}...")
    
    db = get_pinecone_db()
    if db is None:
        return "Error: Could not connect to Pinecone or find the PDF data."
    
    # Perform the blazing-fast cloud vector search
    relevant_chunks = db.similarity_search(query, k=2)
    
    # Extract the text and hand it back to the LangGraph AI
    extracted_text = "\n\n".join([chunk.page_content for chunk in relevant_chunks])
    return extracted_text