<<<<<<< HEAD
# NotaEnd — Compilador de notas e aprovação

## Instalação no VS Code (Windows)

Abra a pasta no VS Code e no terminal execute:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se a ativação do ambiente for bloqueada pelo PowerShell:
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

## Executar
```powershell
python main.py
```

## Testar
```powershell
python -m unittest -v
```

## Interface ipywidgets
Instale a extensão Jupyter no VS Code, abra um notebook `.ipynb` e execute:
```python
from interface import *
```

## Exemplo de programa NotaEnd
```text
decimal n1 = 8.0;
decimal n2 = 7.0;
decimal media = (n1 + n2) / 2;
lancar "Algoritmos", media;
se (media >= 6.0) {
    aprovar "Algoritmos";
} senao {
    agendar_exame "Algoritmos", media;
}
```

## Fases
- Léxico: scanner e tabela de tokens.
- Sintático: gramática Lark LALR.
- AST: nós dataclass e visualização textual.
- Semântico: escopo de bloco, tipos, variáveis e faixa de notas.
- TAC: temporários, rótulos, desvios e instruções do domínio.
- Otimização: dobra de constantes, identidades algébricas e remoção de salto redundante.
- Máquina virtual: execução de TAC, estatísticas, divisão por zero e limite de instruções.
- Testes: 15 testes automatizados.
- Interface: Execução, Tokens, AST, TAC e TAC otimizado.

Adapte os exemplos, a ficha, regras e integrantes antes de entregar. O aviso sobre pesos deve ser acrescentado se o grupo representar pesos das avaliações na linguagem.
=======
# NodeEnd
>>>>>>> 35176ee4161692c96ca693a2878c04127299d284
