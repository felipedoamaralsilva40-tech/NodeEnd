from compiler import *
if __name__ == "__main__":
 r=compilar(EXEMPLOS["Exemplo 1 - Aprovado"])
 print("NOTAEND")
 print("\\n".join(r["saida"]))
 print(r["stats"])
