# Forno da Vila

Projeto acadêmico de Desenvolvimento Web do IESB. A padaria oferece um cardápio on-line e recebe encomendas para retirada em horário combinado. A equipe atualiza o status dos pedidos pelo painel administrativo do Django.

## Preparar o projeto

Use Python 3.12 e execute os comandos a partir da pasta que contém `manage.py`. Em macOS ou Linux, confirme a versão antes de criar o ambiente. Se já houver uma `.venv` criada com outra versão do Python, renomeie essa pasta antes de criar a nova.

```sh
python3.12 --version &&
python3.12 -m venv .venv &&
source .venv/bin/activate &&
python -m pip install -r requirements.txt
```

No Windows, crie o ambiente com `py -3.12 -m venv .venv` e ative-o com `.venv\Scripts\Activate.ps1` no PowerShell. Depois, instale os pacotes com `python -m pip install -r requirements.txt`.

Com o Django instalado e o ambiente ativo, execute:

```sh
python manage.py migrate
python manage.py loaddata sample_products
python manage.py createsuperuser
python manage.py runserver
```

Carregue o cardápio de exemplo em um banco novo. A configuração local usa SQLite e cria o arquivo `db.sqlite3` ao aplicar as migrations.

## Usar o site

- Acesse `http://127.0.0.1:8000/` para consultar os produtos disponíveis.
- Em **Encomendar**, informe pelo menos uma quantidade, nome, telefone com DDD e data e hora de retirada. O agendamento aceita horários entre 7h e 19h, com 30 minutos de antecedência.
- Na confirmação, guarde o código do pedido. A página exibe os itens, os valores e o total.
- Acesse `http://127.0.0.1:8000/admin/` com o usuário administrativo. Em **Produtos**, cadastre itens e ajuste sua disponibilidade. Em **Pedidos**, consulte os detalhes e atualize o status.

## Organização

- `config/` reúne a configuração e as rotas do projeto.
- `bakery/models.py` define produtos, pedidos e itens com o preço unitário registrado na encomenda.
- `bakery/forms.py` valida quantidades, telefone e horário de retirada.
- `bakery/views.py` monta o contexto das telas e grava o pedido e os itens em uma transação.
- `bakery/templates/bakery/` contém as telas do catálogo, da encomenda e da confirmação.
- `bakery/admin.py` configura o painel de produtos e pedidos.

O arquivo `relatorio-forno-da-vila.pdf` contém o tutorial e as capturas das quatro telas.
