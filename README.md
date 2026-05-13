🍺 GameBeer - Sistema de Ranking para Bares

O GameBeer é um sistema de gamificação desenvolvido para bares e choperias. O objetivo é incentivar o consumo através de competitividade, exibindo um ranking em tempo real (estilo placar de jogos) em uma TV, premiando os clientes que mais consomem.

📸 Funcionalidades

    📺 Painel TV (Dashboard): Exibição em tempo real do TOP 10, com animações e layout de pódio.

    📢 Gerenciador de Anúncios: Painel administrativo para controlar propagandas (Imagens e Vídeos) que aparecem ao lado do ranking.

    💰 Caixa Rápido: Interface otimizada para lançar vendas com poucos cliques.

    📊 Histórico: Tooltip inteligente para consulta rápida do consumo do cliente.

    🛡️ Modo Correção: Permite estornar lançamentos errados facilmente.

🛠️ Tecnologias Utilizadas

    Backend: Python 3 + Flask

    Banco de Dados: SQLite (Nativo, sem instalação complexa)

    Frontend: HTML5, CSS3 (Responsivo e Moderno), JavaScript (Fetch API)

🚀 Como Rodar o Projeto

Clone o repositório:

    git clone [https://github.com/SEU-USUARIO/GameBeer.git](https://github.com/SEU-USUARIO/GameBeer.git)
    cd GameBeer


Instale as dependências:

    pip install -r requirements.txt


Execute o servidor:

    python app.py


Acesse no navegador:

    Caixa: http://localhost:5000

    TV: http://localhost:5000/tv

    Admin de Anúncios: http://localhost:5000/admin/anuncios

📂 Estrutura de Arquivos

    app.py: O cérebro do sistema (Rotas e Banco de Dados).

    static/: Arquivos de estilo (CSS) e uploads de mídia.

    templates/: Telas do sistema (HTML).

Desenvolvido por Eduardo Takaya 🍻