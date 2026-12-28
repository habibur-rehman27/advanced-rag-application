# Manual Test Cases

| ID | Module | Test Case | Steps | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|
| TC-01 | Backend | Health check | Backend start kiya, browser mein http://127.0.0.1:8000/health khola | status "ok" aana chahiye | {"status":"ok"} aaya | Pass |
| TC-02 | Backend | TXT file upload | curl.exe se test.txt ko /upload par bheja | File ka naam, characters aur chunks aane chahiye | filename test.txt, total_characters 62, total_chunks 1 | Pass |
| TC-03 | Backend | PDF file upload | curl.exe se test.pdf ko /upload par bheja | Total pages bhi aana chahiye | filename test.pdf, total_pages 1, total_characters 60, total_chunks 1 | Pass |
| TC-04 | Backend | DOCX file upload | curl.exe se test.docx ko /upload par bheja | Text sahi nikalna chahiye | filename test.docx, total_characters 60, total_chunks 1, text sahi nikla | Pass |
| TC-05 | Backend | PNG file reject | curl.exe se test.png ko /upload par bheja | System mana kare, sirf PDF, DOCX, TXT allowed | "Unsupported file type '.png'. Only .pdf, .docx, and .txt files are allowed." | Pass |
| TC-06 | Chunking | Chunking script chalana | python vector_db/chunking.py chalaya | Total chunks print hone chahiye | Total chunks: 3 | Pass |
| TC-07 | Chunking | Refund line chunk mein milna | chunking.py ka output dekha | Refund line found: True | Refund line found: True | Pass |
| TC-08 | Chunking | Khaali text par chunking | chunk_text('') chalaya | Khaali list aaye, error na aaye | [] aaya, koi error nahi | Pass |
| TC-09 | Frontend | Streamlit screen | streamlit run frontend/app.py chalaya | Screen khule, title nazar aaye | Screen khuli, title "Advanced Agentic RAG" nazar aaya | Pass |
| TC-10 | Frontend | Sidebar | Streamlit screen ka sidebar dekha | Knowledge Base aur Documents nazar aayen | Dono nazar aaye | Pass |
| TC-11 | Frontend | System Status | Sidebar mein System Status dekha | Frontend initialized nazar aaye | "Frontend initialized" nazar aaya | Pass |
| TC-12 | Frontend | Chat box band hona | Chat box par click karke type karne ki koshish ki | Chat abhi band ho | Kuch bhi type nahi hua | Pass |

## Summary

- Total test cases: 12
- Pass: 12
- Fail: 0
- Not Run: 0
- Test date: 27 December 2026
