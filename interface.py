import ipywidgets as w
from IPython.display import display,clear_output
from compiler import *
titulo=w.HTML("<h2>NotaEnd Studio</h2><p>Compilador de notas e aprovação</p>")
selecao=w.Dropdown(options=list(EXEMPLOS),description="Exemplo:")
editor=w.Textarea(value=EXEMPLOS[selecao.value],layout=w.Layout(width="100%",height="240px"))
visao=w.ToggleButtons(options=["Execução","Tokens","AST","TAC","TAC otimizado"])
botao=w.Button(description="Compilar",button_style="success")
painel=w.Output()
def troca(c):editor.value=EXEMPLOS[c["new"]]
selecao.observe(troca,names="value")
def rodar(_):
 with painel:
  clear_output()
  try:
   if visao.value=="Tokens":
    for t in tokens(editor.value):print(t)
   elif visao.value=="AST":print(mostrar_ast(analisar(editor.value)))
   else:
    r=compilar(editor.value)
    if visao.value=="TAC":print(formatar_tac(r["tac"]))
    elif visao.value=="TAC otimizado":print(formatar_tac(r["tac_otimizado"]))
    else:
     print("SAÍDA");print("\\n".join(r["saida"]))
     print("\\nESTATÍSTICAS",r["stats"])
  except ErroNotaEnd as e:print("ERRO:",e)
botao.on_click(rodar)
display(w.VBox([titulo,selecao,editor,visao,botao,painel]))
