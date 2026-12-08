# Site do Sniffer Studio

Fonte do site studiosniffer.com. Os textos (PT e EN), os filmes e os sócios ficam em `content.json`.
Para gerar o site: `python3 build.py` (precisa de Jinja2). A saída vai para `dist/`, que é copiada para a raiz deste repositório.
Mídia em `src/assets/` (não duplicada aqui para não dobrar o tamanho do repositório; os arquivos publicados estão em `/assets/`):
capas em loop (`films/<slug>-loop.mp4`), filmes (`films/<slug>.mp4`, 1080p H.264 CRF 23, até 4,5 Mb/s), pôster (`films/<slug>-poster.jpg`),
bastidores (`<slug>-story.jpg`, `<slug>-final.jpg`), retratos (`people/`), `reel.mp4`, `logo.png`, `logo-mark.png`.
Para regenerar, copiar `/assets/` para `src/assets/` antes de rodar o build.
