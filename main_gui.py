"""
RAG System - GUI Version
Modern dark theme interface with Ollama + ChromaDB
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import queue
from datetime import datetime
import sys
from pathlib import Path

# Import core functions from main.py
sys.path.insert(0, str(Path(__file__).parent))
from main import (
    load_documents, create_vector_store, load_vector_store,
    search_documents, generate_with_ollama, generate_answer,
    OLLAMA_MODEL
)


class RAGApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🦙 RAG System - AI Document Search")
        self.root.geometry("1000x700")
        self.root.configure(bg="#1e1e1e")
        
        # Queue for thread-safe GUI updates
        self.response_queue = queue.Queue()
        
        # State
        self.mode = "search"  # search or ollama
        self.collection = None
        self.stats = {
            "questions_asked": 0,
            "search_mode_count": 0,
            "ollama_mode_count": 0
        }
        
        self.setup_ui()
        self.load_rag_system()
        self.check_queue()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg="#2d2d2d", height=80)
        title_frame.pack(fill="x", padx=10, pady=10)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🦙 RAG System",
            font=("Segoe UI", 24, "bold"),
            bg="#2d2d2d",
            fg="#00ff88"
        )
        title_label.pack(side="left", padx=20, pady=20)
        
        subtitle = tk.Label(
            title_frame,
            text="AI-Powered Document Search & Question Answering",
            font=("Segoe UI", 10),
            bg="#2d2d2d",
            fg="#888888"
        )
        subtitle.pack(side="left", padx=20, pady=20)
        
        # Mode buttons
        mode_frame = tk.Frame(self.root, bg="#1e1e1e")
        mode_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.search_btn = tk.Button(
            mode_frame,
            text="🔍 Search Mode",
            command=lambda: self.set_mode("search"),
            font=("Segoe UI", 11, "bold"),
            bg="#00ff88",
            fg="#000000",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.search_btn.pack(side="left", padx=5)
        
        self.ollama_btn = tk.Button(
            mode_frame,
            text="🦙 AI Mode",
            command=lambda: self.set_mode("ollama"),
            font=("Segoe UI", 11),
            bg="#2d2d2d",
            fg="#ffffff",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.ollama_btn.pack(side="left", padx=5)
        
        # Stats label
        self.stats_label = tk.Label(
            mode_frame,
            text="Questions: 0 | Search: 0 | AI: 0",
            font=("Segoe UI", 9),
            bg="#1e1e1e",
            fg="#888888"
        )
        self.stats_label.pack(side="right", padx=10)
        
        # Chat display
        chat_frame = tk.Frame(self.root, bg="#1e1e1e")
        chat_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#2d2d2d",
            fg="#ffffff",
            insertbackground="#00ff88",
            relief="flat",
            padx=15,
            pady=15
        )
        self.chat_display.pack(fill="both", expand=True)
        self.chat_display.config(state="disabled")
        
        # Configure tags for styling
        self.chat_display.tag_config("user", foreground="#00ff88", font=("Consolas", 10, "bold"))
        self.chat_display.tag_config("ai", foreground="#88ddff")
        self.chat_display.tag_config("system", foreground="#ffaa00")
        self.chat_display.tag_config("time", foreground="#666666", font=("Consolas", 8))
        
        # Input area
        input_frame = tk.Frame(self.root, bg="#1e1e1e")
        input_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.input_field = tk.Entry(
            input_frame,
            font=("Segoe UI", 12),
            bg="#2d2d2d",
            fg="#ffffff",
            insertbackground="#00ff88",
            relief="flat",
            bd=0
        )
        self.input_field.pack(side="left", fill="both", expand=True, ipady=10, padx=(0, 10))
        self.input_field.bind("<Return>", lambda e: self.send_question())
        
        self.send_btn = tk.Button(
            input_frame,
            text="Send ➤",
            command=self.send_question,
            font=("Segoe UI", 11, "bold"),
            bg="#00ff88",
            fg="#000000",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.send_btn.pack(side="right")
        
        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Ready",
            font=("Segoe UI", 9),
            bg="#2d2d2d",
            fg="#888888",
            anchor="w",
            padx=10,
            pady=5
        )
        self.status_label.pack(fill="x", padx=10, pady=(0, 10))
    
    def set_mode(self, mode):
        """Switch between search and ollama modes"""
        self.mode = mode
        
        if mode == "search":
            self.search_btn.config(bg="#00ff88", fg="#000000", font=("Segoe UI", 11, "bold"))
            self.ollama_btn.config(bg="#2d2d2d", fg="#ffffff", font=("Segoe UI", 11))
            self.add_message("system", "🔍 Switched to Search Mode (documents only)")
        else:
            self.search_btn.config(bg="#2d2d2d", fg="#ffffff", font=("Segoe UI", 11))
            self.ollama_btn.config(bg="#00ff88", fg="#000000", font=("Segoe UI", 11, "bold"))
            self.add_message("system", f"🦙 Switched to AI Mode (using {OLLAMA_MODEL})")
    
    def add_message(self, sender, message):
        """Add a message to the chat display"""
        self.chat_display.config(state="normal")
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if sender == "user":
            self.chat_display.insert("end", f"\n[{timestamp}] ", "time")
            self.chat_display.insert("end", "YOU: ", "user")
            self.chat_display.insert("end", f"{message}\n")
        elif sender == "ai":
            self.chat_display.insert("end", f"\n[{timestamp}] ", "time")
            mode_label = "🔍 SEARCH" if self.mode == "search" else "🦙 AI"
            self.chat_display.insert("end", f"{mode_label}: ", "ai")
            self.chat_display.insert("end", f"{message}\n")
        elif sender == "system":
            self.chat_display.insert("end", f"\n[{timestamp}] ", "time")
            self.chat_display.insert("end", f"⚙️  {message}\n", "system")
        
        self.chat_display.see("end")
        self.chat_display.config(state="disabled")
    
    def update_stats(self):
        """Update statistics display"""
        self.stats_label.config(
            text=f"Questions: {self.stats['questions_asked']} | "
                 f"Search: {self.stats['search_mode_count']} | "
                 f"AI: {self.stats['ollama_mode_count']}"
        )
    
    def load_rag_system(self):
        """Load or create the vector database"""
        def load():
            self.status_label.config(text="Loading RAG system...")
            self.collection = load_vector_store()
            
            if self.collection is None:
                documents = load_documents()
                if documents:
                    self.collection = create_vector_store(documents)
                    self.response_queue.put(("system", "✅ Vector database created successfully"))
                else:
                    self.response_queue.put(("system", "❌ No documents found"))
                    return
            else:
                self.response_queue.put(("system", "✅ Vector database loaded"))
            
            self.response_queue.put(("ready", None))
        
        thread = threading.Thread(target=load, daemon=True)
        thread.start()
    
    def send_question(self):
        """Handle sending a question"""
        question = self.input_field.get().strip()
        if not question or self.collection is None:
            return
        
        self.input_field.delete(0, "end")
        self.add_message("user", question)
        self.send_btn.config(state="disabled", text="Processing...")
        self.status_label.config(text=f"Processing in {self.mode} mode...")
        
        # Update stats
        self.stats["questions_asked"] += 1
        if self.mode == "search":
            self.stats["search_mode_count"] += 1
        else:
            self.stats["ollama_mode_count"] += 1
        self.update_stats()
        
        # Process in background thread
        def process():
            try:
                results = search_documents(self.collection, question)
                answer = generate_answer(question, results["documents"][0], self.mode)
                self.response_queue.put(("ai", answer))
            except Exception as e:
                self.response_queue.put(("system", f"❌ Error: {str(e)}"))
            finally:
                self.response_queue.put(("done", None))
        
        thread = threading.Thread(target=process, daemon=True)
        thread.start()
    
    def check_queue(self):
        """Check for messages from background threads"""
        try:
            while True:
                msg_type, msg_content = self.response_queue.get_nowait()
                
                if msg_type in ["user", "ai", "system"]:
                    self.add_message(msg_type, msg_content)
                elif msg_type == "ready":
                    self.status_label.config(text="Ready - Ask a question!")
                elif msg_type == "done":
                    self.send_btn.config(state="normal", text="Send ➤")
                    self.status_label.config(text="Ready")
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)


def main():
    root = tk.Tk()
    app = RAGApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
