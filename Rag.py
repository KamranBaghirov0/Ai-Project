import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings  
from langchain_community.vectorstores import FAISS
from langchain.prompts import PromptTemplate

# YENİ və rəsmi Google GenAI kitabxanası
from google import genai

# API açarını .env faylından yükləyirik
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

def load_and_chunk_document(file_path):
    print(f"Sənəd oxunur: {file_path}...")
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200,
        length_function=len
    )
    
    chunks = text_splitter.split_documents(documents)
    print(f"Uğurlu! Sənəd {len(chunks)} ədəd parçaya (chunk) bölündü.")
    return chunks

def get_or_create_vector_store(pdf_name, index_name="faiss_index"):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    if os.path.exists(index_name):
        print(f"\n[{index_name}] adlı lokal vektor bazası tapıldı! Hazır məlumatlar yüklənir...")
        vector_store = FAISS.load_local(index_name, embeddings, allow_dangerous_deserialization=True)
        return vector_store
    
    print(f"\nLokal baza tapılmadı. Yeni vektor bazası yaradılır...")
    chunks = load_and_chunk_document(pdf_name)
    print("Parçalar vektorlaşdırılır... Bu bir az vaxt ala bilər.")
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(index_name)
    return vector_store

if __name__ == "__main__":
    pdf_name = "test.pdf" 
    
    if os.path.exists(pdf_name):
        vector_store = get_or_create_vector_store(pdf_name)
        
        query = "İlon Mask Marsa nə vaxt gedəcək?"
        print(f"\nOxşarlıq axtarışı (Similarity search) edilir: '{query}'")
        
        # 3 ən uyğun mətni tapırıq
        results = vector_store.similarity_search(query, k=3)
        retrieved_context = "\n\n".join([doc.page_content for doc in results])
        
        prompt_template = """
Sən peşəkar bir süni intellekt asistanısan.
Aşağıdakı KONTEKST hissəsində sənə təqdim edilən məlumatlardan istifadə edərək istifadəçinin SUAL-ına dəqiq və aydın cavab ver.
Əgər cavab KONTEKST-də yoxdursa, "Bu barədə məlumatım yoxdur" deyə cavab ver. Qətiyyən özündən məlumat uydurma.

KONTEKST:
{context}

SUAL: 
{question}

CAVAB:
"""
        PROMPT = PromptTemplate(
            template=prompt_template, 
            input_variables=["context", "question"]
        )
        final_prompt = PROMPT.format(context=retrieved_context, question=query)
        
        # --- 5-Cİ MƏRHƏLƏ (CAVAB GENERASİYASI VƏ İSTİNAD) ---
        print("\nSüni İntellekt (Gemini) cavab hazırlayır...")
        
        client = genai.Client(api_key=api_key)
        
        # Sənin xatırlatdığın doğru model adını tətbiq etdik
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=final_prompt
        )
        
        print("\n================= SÜNİ İNTELLEKTİN CAVABI =================")
        print(response.text)
        print("=========================================================\n")
        
        print("İSTİFADƏ OLUNAN MƏNBƏLƏR:")
        for i, doc in enumerate(results, 1):
            source_file = doc.metadata.get('source', 'Naməlum fayl')
            page_num = doc.metadata.get('page', 0) + 1 
            print(f"Mənbə {i}: Fayl: {source_file}, Səhifə: {page_num}")
            
    else:
        print(f"Xəta: '{pdf_name}' adlı fayl tapılmadı!")