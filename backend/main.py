import os
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from dotenv import load_dotenv

# LangChain & AI imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_pinecone import PineconeVectorStore
from langchain_community.document_loaders import WikipediaLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA

from langchain_huggingface import HuggingFaceEmbeddings
import time
import requests

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import auth, models, db
load_dotenv()

app = FastAPI(title="Wiki AI: Wikipedia Brain")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
# --- INITIALIZE MODELS ---

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
#embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
index_name = os.getenv("PINECONE_INDEX_NAME", "sentinelle-index")

# --- SCHEMAS ---
class IngestRequest(BaseModel):
    topic: str

class QueryRequest(BaseModel):
    question: str




# --- ENDPOINTS ---

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(db.get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/ingest")
async def ingest_data(request: IngestRequest, background_tasks: BackgroundTasks,
                      token: str = Depends(oauth2_scheme)
                      ):
    """
    Scrapes Wikipedia for a topic and saves it to Pinecone.
    Uses BackgroundTasks so the user doesn't have to wait for the scraping to finish.
    """

    def process_wikipedia():
        # 1. Load from Wiki
        loader = WikipediaLoader(query=request.topic, load_max_docs=1)
        raw_docs = loader.load()
        
        # 2. Split into chunks
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        docs = splitter.split_documents(raw_docs)
        
        # 3. Upsert to Pinecone
        PineconeVectorStore.from_documents(docs, embeddings, index_name=index_name)
        print(f"Successfully indexed: {request.topic}")

    background_tasks.add_task(process_wikipedia)
    return {"message": f"Started indexing '{request.topic}' in the background."}


@app.post("/ask")
async def ask_question(request: QueryRequest):
    """
    Searches Pinecone for context and answers the user's question.
    """
    # Connect to the existing index
    vectorstore = PineconeVectorStore(index_name=index_name, embedding=embeddings)
    
    # Create the RAG chain
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3})
    )
    
    response = qa_chain.invoke(request.question)
    return {"answer": response["result"]}

