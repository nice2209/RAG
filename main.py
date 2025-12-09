"""
RAG (Retrieval-Augmented Generation) 시스템
ChromaDB + Ollama 로컬 LLM
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import requests
from datetime import datetime
import time

load_dotenv()

import chromadb

# =============================================
# 상수 정의
# =============================================
DOCUMENTS_DIR = Path(__file__).parent / "documents"
CHROMA_DB_DIR = Path(__file__).parent / "chroma_db_free"
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gemma3:4b"

# 통계 추적
stats = {
    "questions_asked": 0,
    "search_mode_count": 0,
    "ollama_mode_count": 0,
    "total_response_time": 0,
    "session_start": None
}


def print_banner():
    """멋진 ASCII 아트 배너 출력"""
    banner = """
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   ██████╗  █████╗  ██████╗     ███████╗██╗   ██╗███████╗       ║
║   ██╔══██╗██╔══██╗██╔════╝     ██╔════╝╚██╗ ██╔╝██╔════╝       ║
║   ██████╔╝███████║██║  ███╗    ███████╗ ╚████╔╝ ███████╗       ║
║   ██╔══██╗██╔══██║██║   ██║    ╚════██║  ╚██╔╝  ╚════██║       ║
║   ██║  ██║██║  ██║╚██████╔╝    ███████║   ██║   ███████║       ║
║   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝     ╚══════╝   ╚═╝   ╚══════╝       ║
║                                                                  ║
║           📚 Retrieval-Augmented Generation System              ║
║                  Powered by ChromaDB + Ollama                   ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_help():
    """도움말 출력"""
    help_text = """
┌────────────────────────────────────────────────────────────────┐
│                        🎯 명령어 안내                           │
├────────────────────────────────────────────────────────────────┤
│  search   │ 🔍 검색 모드 (문서 검색만, AI 답변 없음)           │
│  ollama   │ 🦙 Ollama 모드 (로컬 AI로 답변 생성)               │
│  stats    │ 📊 세션 통계 보기                                  │
│  help     │ ❓ 이 도움말 표시                                  │
│  quit     │ 🚪 프로그램 종료                                   │
└────────────────────────────────────────────────────────────────┘
"""
    print(help_text)


def print_stats():
    """통계를 ASCII 아트로 출력"""
    if stats["session_start"] is None:
        return
    
    session_duration = int(time.time() - stats["session_start"])
    minutes = session_duration // 60
    seconds = session_duration % 60
    
    avg_response_time = 0
    if stats["questions_asked"] > 0:
        avg_response_time = stats["total_response_time"] / stats["questions_asked"]
    
    stats_display = f"""
╔══════════════════════════════════════════════════════════════════╗
║                         📊 세션 통계                             ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  ⏱️  세션 시간: {minutes}분 {seconds}초                                         ║
║  ❓ 총 질문 수: {stats["questions_asked"]}개                                           ║
║  🔍 검색 모드: {stats["search_mode_count"]}회                                          ║
║  🦙 Ollama 모드: {stats["ollama_mode_count"]}회                                      ║
║  ⚡ 평균 응답 시간: {avg_response_time:.2f}초                                   ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
    print(stats_display)


def load_documents():
    """documents 폴더에서 모든 텍스트 파일을 로드합니다."""
    print("\n🔄 문서 로딩 중...")
    
    if not DOCUMENTS_DIR.exists():
        print(f"❌ 문서 폴더가 존재하지 않습니다: {DOCUMENTS_DIR}")
        return []
    
    documents = []
    for txt_file in DOCUMENTS_DIR.glob("*.txt"):
        with open(txt_file, "r", encoding="utf-8") as f:
            content = f.read()
            documents.append({
                "content": content,
                "source": txt_file.name
            })
    
    print(f"✅ {len(documents)}개의 문서를 로드했습니다.")
    return documents


def split_text(text, chunk_size=500, overlap=50):
    """텍스트를 청크로 분할합니다."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def create_vector_store(documents):
    """문서를 벡터화하여 ChromaDB에 저장합니다."""
    print("🔄 벡터 데이터베이스 생성 중...")
    
    client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
    
    try:
        client.delete_collection("rag_documents")
    except:
        pass
    
    collection = client.create_collection(
        name="rag_documents",
        metadata={"hnsw:space": "cosine"}
    )
    
    all_chunks = []
    all_ids = []
    all_metadata = []
    
    chunk_id = 0
    for doc in documents:
        chunks = split_text(doc["content"])
        for chunk in chunks:
            all_chunks.append(chunk)
            all_ids.append(f"chunk_{chunk_id}")
            all_metadata.append({"source": doc["source"]})
            chunk_id += 1
    
    collection.add(
        documents=all_chunks,
        ids=all_ids,
        metadatas=all_metadata
    )
    
    print(f"✅ {len(all_chunks)}개의 청크가 벡터화되었습니다.")
    return collection


def load_vector_store():
    """기존 벡터 데이터베이스를 로드합니다."""
    if not CHROMA_DB_DIR.exists():
        return None
    
    print("🔄 기존 벡터 데이터베이스 로딩 중...")
    
    client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
    
    try:
        collection = client.get_collection("rag_documents")
        print("✅ 벡터 데이터베이스 로드 완료")
        return collection
    except:
        return None


def search_documents(collection, query, n_results=3):
    """관련 문서를 검색합니다."""
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    return results


def generate_with_ollama(prompt):
    """Ollama 로컬 LLM으로 텍스트 생성"""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=120
        )
        if response.status_code == 200:
            return response.json().get("response", ""), None
        return None, f"Ollama 오류: {response.status_code}"
    except requests.exceptions.ConnectionError:
        return None, "Ollama가 실행 중이 아닙니다. 'ollama serve' 명령으로 Ollama를 먼저 시작하세요."
    except Exception as e:
        return None, str(e)


def generate_answer(query, context_docs, mode="search"):
    """답변을 생성합니다."""
    context = "\n\n".join(context_docs)
    
    if mode == "search":
        # 검색 전용 모드
        return f"""
┌────────────────────────────────────────────────────────────────┐
│ 🔍 검색 결과                                                    │
└────────────────────────────────────────────────────────────────┘

질문: {query}

📄 관련 문서 내용:
{'─' * 64}
{context[:1500]}
{'─' * 64}

💡 검색 모드는 문서만 검색합니다.
   AI 답변을 원하시면 'ollama' 모드로 전환하세요.
"""
    
    elif mode == "ollama":
        # Ollama 프롬프트
        prompt = f"""아래 문서를 참고하여 질문에 한국어로 답변하세요.

[참고 문서]
{context}

[질문]
{query}

[답변]
"""
        
        answer, error = generate_with_ollama(prompt)
        if answer:
            return f"""
┌────────────────────────────────────────────────────────────────┐
│ 🦙 Ollama AI 답변                                               │
└────────────────────────────────────────────────────────────────┘

{answer}
"""
        return f"""
┌────────────────────────────────────────────────────────────────┐
│ ❌ Ollama 오류                                                  │
└────────────────────────────────────────────────────────────────┘

{error}

검색된 문서 내용:
{'─' * 64}
{context[:1000]}
"""
    
    return context[:1500]


def print_sources(metadatas, documents, show=True):
    """출처 문서를 출력합니다."""
    if not show:
        return
    
    print("\n┌────────────────────────────────────────────────────────────────┐")
    print("│ 📚 참고 문서                                                    │")
    print("└────────────────────────────────────────────────────────────────┘")
    
    for i, (meta, doc) in enumerate(zip(metadatas[0], documents[0]), 1):
        source = meta.get("source", "알 수 없음")
        preview = doc[:70].replace("\n", " ") + "..."
        print(f"  [{i}] 📄 {source}")
        print(f"      {preview}")
    print()


def ask_question(collection, question, mode="search"):
    """질문을 처리합니다."""
    start_time = time.time()
    
    print(f"\n{'═' * 64}")
    print(f"❓ 질문: {question}")
    print(f"{'═' * 64}")
    
    if mode == "ollama":
        print("⏳ AI 답변 생성 중...")
    
    # 검색
    results = search_documents(collection, question)
    
    # 답변 생성
    answer = generate_answer(question, results["documents"][0], mode)
    
    # 답변 출력
    print(answer)
    
    # 출처 출력 (검색 모드에만 표시)
    print_sources(results["metadatas"], results["documents"], show=(mode == "search"))
    
    # 통계 업데이트
    elapsed_time = time.time() - start_time
    stats["questions_asked"] += 1
    stats["total_response_time"] += elapsed_time
    
    if mode == "search":
        stats["search_mode_count"] += 1
    elif mode == "ollama":
        stats["ollama_mode_count"] += 1
    
    print(f"⏱️  응답 시간: {elapsed_time:.2f}초\n")


def main():
    """메인 함수"""
    # 세션 시작 시간 기록
    stats["session_start"] = time.time()
    
    # 배너 출력
    print_banner()
    
    # 벡터 DB 로드 또는 생성
    collection = load_vector_store()
    
    if collection is None:
        documents = load_documents()
        if not documents:
            print("❌ 로드된 문서가 없습니다.")
            sys.exit(1)
        collection = create_vector_store(documents)
    
    print("\n✅ RAG 시스템이 준비되었습니다!")
    print_help()
    
    mode = "search"  # 기본: 검색 모드
    
    while True:
        try:
            mode_emoji = "🔍" if mode == "search" else "🦙"
            mode_name = "검색" if mode == "search" else "Ollama"
            
            user_input = input(f"\n{mode_emoji} [{mode_name}] 질문 입력 ❯ ").strip()
            
            if not user_input:
                continue
            
            cmd = user_input.lower()
            
            if cmd in ["quit", "exit", "종료", "q"]:
                print("\n" + "═" * 64)
                print_stats()
                print("👋 RAG 시스템을 종료합니다. 감사합니다!")
                print("═" * 64 + "\n")
                break
            
            elif cmd == "search":
                mode = "search"
                print("\n✅ 🔍 검색 모드로 전환되었습니다.")
                continue
            
            elif cmd == "ollama":
                mode = "ollama"
                print("\n✅ 🦙 Ollama 모드로 전환되었습니다.")
                continue
            
            elif cmd == "stats":
                print_stats()
                continue
            
            elif cmd == "help":
                print_help()
                continue
            
            # 질문 처리
            ask_question(collection, user_input, mode)
            
        except KeyboardInterrupt:
            print("\n\n" + "═" * 64)
            print_stats()
            print("👋 RAG 시스템을 종료합니다!")
            print("═" * 64 + "\n")
            break


if __name__ == "__main__":
    main()
