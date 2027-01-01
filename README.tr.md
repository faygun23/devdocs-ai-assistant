# DevDocs AI Assistant

[English](README.md) · [Proje raporu](docs/project-report.pdf) · [Uygulama notları](docs/implementation.md)

DevDocs, teknik belgeleri tarar ve seçilen metinleri numaralandırır. İsterseniz Ollama, bilgisayarınızda çalışan bir dil modeliyle bu metinlerden yanıt üretir. Komut satırında ve Streamlit arayüzünde aynı arama akışı kullanılır.

## Hızlı başlangıç

Python 3.11 veya 3.12 ile proje klasöründe PowerShell'i açın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --keyword "useEffect"
.\.venv\Scripts\python.exe main.py --no-llm --query "How to prevent React re-renders?"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

İlk çalıştırmada metni tokenlara ayıran araç ve MiniLM modeli internetten indirilir. Arayüzde yalnızca arama yapmak için **Generate answer with Ollama** seçimini kaldırın. Yanıt üretmek için [Ollama](https://ollama.com/download) kurup `ollama pull llama3:8b` komutunu çalıştırın.

## Ne beklemeli?

- React örneğiyle yapılan denemede ilk iki sırada React belgeleri geldi. Üçüncü sonuç ilgisiz bir Git belgesiydi. Puan, belgenin sorguya göre sıralanmasını sağlar.
- Web araması örnek verilerle çalışır. Güncel bilgi için canlı bir sorgu göndermez.
- Proje, ders kapsamında MCP adıyla ele alınan kaynak seçimini Python içinde yapar. Standart bir MCP sunucusu sunmaz.
- Yeni belgeleri doğrudan `data/documents/` altına koyun. Uygulamayı kapatıp `data/vector_db/` klasörünü proje dışına taşıyın. Sonraki açılışta indeks yeniden oluşturulur.

**Ekip**

Mehmet Furkan Turan · Mustafa Murat Hazneci · Fatih Aygün

Çankaya Üniversitesi, CENG 517, 2025–2026 Güz.
