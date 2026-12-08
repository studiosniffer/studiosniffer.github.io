# Site do Sniffer Studio

Fonte do site studiosniffer.com. Os textos (PT e EN), os filmes e os sócios ficam em `content.json`.
Para gerar o site: `python3 build.py` (precisa de Jinja2). A saída vai para `dist/`, que é copiada para a raiz deste repositório.
Mídia opcional em `src/assets/`: capas em loop (`films/<slug>-loop.mp4`), bastidores (`<slug>-story.jpg`, `<slug>-final.jpg`), retratos (`people/`), `reel.mp4`, `logo.png`.
