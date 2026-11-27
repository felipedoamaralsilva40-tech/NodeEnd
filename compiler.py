from dataclasses import dataclass, field
from lark import Lark, Transformer
import re

GRAMATICA = r'''
start: comando*
?comando: declaracao | atribuicao | mostrar | se | enquanto | lancar | aprovar | reprovar | agendar
declaracao: TIPO NOME "=" expr ";"
atribuicao: NOME "=" expr ";"
mostrar: "mostrar" expr ";"
se: "se" "(" expr ")" bloco ["senao" bloco]
enquanto: "enquanto" "(" expr ")" bloco
bloco: "{" comando* "}"
lancar: "lancar" TEXTO "," expr ";"
aprovar: "aprovar" TEXTO ";"
reprovar: "reprovar" TEXTO ";"
agendar: "agendar_exame" TEXTO "," expr ";"
?expr: orx
?orx: andx | orx "ou" andx -> ou
?andx: eq | andx "e" eq -> e
?eq: cmp | eq "==" cmp -> igual | eq "!=" cmp -> diferente
?cmp: soma | cmp ">=" soma -> maior_igual | cmp "<=" soma -> menor_igual | cmp ">" soma -> maior | cmp "<" soma -> menor
?soma: termo | soma "+" termo -> soma | soma "-" termo -> sub
?termo: un | termo "*" un -> mult | termo "/" un -> div
?un: "-" un -> neg | "nao" un -> nao | atom
?atom: NUM_DEC -> decimal | NUM_INT -> inteiro | TEXTO -> texto | "verdadeiro" -> verdadeiro | "falso" -> falso | NOME -> variavel | "(" expr ")"
TIPO.2: "inteiro"|"decimal"|"texto"|"logico"
NUM_DEC: /[0-9]+\.[0-9]+/
NUM_INT: /[0-9]+/
TEXTO: /"[^"\n]*"/
NOME: /[a-zA-Z_][a-zA-Z0-9_]*/
COMENTARIO: /\/\/[^\n]*/
%import common.WS
%ignore WS
%ignore COMENTARIO
'''
PARSER=Lark(GRAMATICA,parser="lalr",lexer="contextual",propagate_positions=True)

@dataclass
class No:
    tipo:str
    valor:object=None
    filhos:list=field(default_factory=list)
    linha:int=1

class AST(Transformer):
    def start(self,x): return No("programa",filhos=list(x))
    def bloco(self,x): return No("bloco",filhos=list(x))
    def declaracao(self,x): return No("decl",str(x[1]),[x[0],x[2]],getattr(x[1],"line",1))
    def atribuicao(self,x): return No("atr",str(x[0]),[x[1]],getattr(x[0],"line",1))
    def mostrar(self,x): return No("mostrar",filhos=[x[0]])
    def se(self,x): return No("se",filhos=list(x))
    def enquanto(self,x): return No("enquanto",filhos=list(x))
    def lancar(self,x): return No("lancar",str(x[0])[1:-1],[x[1]])
    def aprovar(self,x): return No("aprovar",str(x[0])[1:-1])
    def reprovar(self,x): return No("reprovar",str(x[0])[1:-1])
    def agendar(self,x): return No("agendar_exame",str(x[0])[1:-1],[x[1]])
    def inteiro(self,x): return No("lit",int(x[0]),linha=x[0].line)
    def decimal(self,x): return No("lit",float(x[0]),linha=x[0].line)
    def texto(self,x): return No("lit",str(x[0])[1:-1],linha=x[0].line)
    def verdadeiro(self,x): return No("lit",True)
    def falso(self,x): return No("lit",False)
    def variavel(self,x): return No("var",str(x[0]),linha=x[0].line)
    def _b(self,x,o): return No("bin",o,list(x))
    def soma(self,x): return self._b(x,"+")
    def sub(self,x): return self._b(x,"-")
    def mult(self,x): return self._b(x,"*")
    def div(self,x): return self._b(x,"/")
    def maior(self,x): return self._b(x,">")
    def menor(self,x): return self._b(x,"<")
    def maior_igual(self,x): return self._b(x,">=")
    def menor_igual(self,x): return self._b(x,"<=")
    def igual(self,x): return self._b(x,"==")
    def diferente(self,x): return self._b(x,"!=")
    def e(self,x): return self._b(x,"e")
    def ou(self,x): return self._b(x,"ou")
    def neg(self,x): return No("un","-",list(x))
    def nao(self,x): return No("un","nao",list(x))

class ErroNotaEnd(Exception):
    def __init__(self,fase,msg,linha=1,coluna=1,dica=""):
        self.fase,self.linha,self.coluna,self.dica=fase,linha,coluna,dica
        super().__init__(f"[{fase}] linha {linha}, coluna {coluna}: {msg}"+(f" | Dica: {dica}" if dica else ""))

RESERVADAS=["inteiro","decimal","texto","logico","mostrar","se","senao","enquanto","lancar","aprovar","reprovar","agendar_exame","e","ou","nao","verdadeiro","falso"]
def tokens(src):
    rx=re.compile(r'(?P<COMENTARIO>//[^\n]*)|(?P<DECIMAL>\d+\.\d+)|(?P<INTEIRO>\d+)|(?P<TEXTO>"[^"\n]*")|(?P<OPERADOR>>=|<=|==|!=|[+*/=<>(){};,\-])|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)|(?P<ESPACO>\s+)|(?P<INVALIDO>.)')
    out=[]
    for m in rx.finditer(src):
        k,v=m.lastgroup,m.group()
        ln=src.count("\n",0,m.start())+1; col=m.start()-(src.rfind("\n",0,m.start())+1)+1
        if k in ("ESPACO","COMENTARIO"): continue
        if k=="INVALIDO": raise ErroNotaEnd("léxico",f"caractere inválido {v!r}",ln,col,"Use aspas duplas para textos e operadores válidos.")
        if k=="IDENT" and v in RESERVADAS:
            k="RESERVADA_"+v.upper()
        elif k=="OPERADOR":
            nomes={"+":"MAIS","-":"MENOS","*":"VEZES","/":"DIVIDE","=":"ATRIBUICAO",
                   ">":"MAIOR","<":"MENOR",">=":"MAIOR_IGUAL","<=":"MENOR_IGUAL",
                   "==":"IGUAL_IGUAL","!=":"DIFERENTE","(":"ABRE_PARENTESE",
                   ")":"FECHA_PARENTESE","{":"ABRE_CHAVE","}":"FECHA_CHAVE",
                   ";":"PONTO_VIRGULA",",":"VIRGULA"}
            k=nomes.get(v,"OPERADOR")
        out.append((k,v,ln,col))
    return out

def analisar(src):
    tokens(src)
    try:return AST().transform(PARSER.parse(src))
    except Exception as e:
        if isinstance(e,ErroNotaEnd):raise
        raise ErroNotaEnd("sintático","estrutura inválida; confira ;, parênteses e chaves",getattr(e,"line",1) or 1,getattr(e,"column",1) or 1,"Ex.: decimal nota = 7.5;") from e

def mostrar_ast(n,d=0):
    return "\\n".join(["  "*d+f"{n.tipo}: {n.valor if n.valor is not None else ''}".rstrip()]+[mostrar_ast(x,d+1) for x in n.filhos])

def opcalc(o,a,b):
    return {"+":lambda:a+b,"-":lambda:a-b,"*":lambda:a*b,"/":lambda:a/b,">":lambda:a>b,"<":lambda:a<b,">=":lambda:a>=b,"<=":lambda:a<=b,"==":lambda:a==b,"!=":lambda:a!=b,"e":lambda:a and b,"ou":lambda:a or b}[o]()

def const(n):
    if n.tipo=="lit":return n.valor
    if n.tipo=="un":
        v=const(n.filhos[0]);return -v if n.valor=="-" else not v
    if n.tipo=="bin":
        a,b=map(const,n.filhos)
        if a is not None and b is not None:
            try:return opcalc(n.valor,a,b)
            except:return None
    return None

class Semantico:
    def __init__(self):self.scopes=[{}];self.errors=[]
    def expr(self,n):
        if n.tipo=="lit":
            v=n.valor;return "logico" if isinstance(v,bool) else "inteiro" if isinstance(v,int) else "decimal" if isinstance(v,float) else "texto"
        if n.tipo=="var":
            for s in reversed(self.scopes):
                if n.valor in s:return s[n.valor]
            self.errors.append(ErroNotaEnd("semântico",f"variável '{n.valor}' não declarada",n.linha,1,"Declare antes de usar."));return None
        if n.tipo=="un":
            t=self.expr(n.filhos[0])
            if n.valor=="nao" and t!="logico":self.errors.append(ErroNotaEnd("semântico","'nao' exige lógico"))
            if n.valor=="-" and t not in ("inteiro","decimal"):self.errors.append(ErroNotaEnd("semântico","sinal negativo exige número"))
            return "logico" if n.valor=="nao" else t
        if n.tipo=="bin":
            a,b=map(self.expr,n.filhos);o=n.valor
            if o in ("+","-","*","/"):
                if o=="+" and a==b=="texto":return "texto"
                if a not in ("inteiro","decimal") or b not in ("inteiro","decimal"):self.errors.append(ErroNotaEnd("semântico",f"{o} exige números"))
                return "decimal" if "decimal" in (a,b) or o=="/" else "inteiro"
            if o in ("e","ou") and (a!="logico" or b!="logico"):self.errors.append(ErroNotaEnd("semântico",f"{o} exige lógico"))
            return "logico"
    def bloco(self,cmds,escopo=True):
        if escopo:self.scopes.append({})
        for c in cmds:self.cmd(c)
        if escopo:self.scopes.pop()
    def cmd(self,c):
        if c.tipo=="decl":
            typ=str(c.filhos[0]);t=self.expr(c.filhos[1])
            if c.valor in self.scopes[-1]:self.errors.append(ErroNotaEnd("semântico",f"{c.valor} já declarada"))
            elif t and typ!=t and not(typ=="decimal" and t=="inteiro"):self.errors.append(ErroNotaEnd("semântico",f"tipo incompatível: {typ} recebeu {t}"))
            self.scopes[-1][c.valor]=typ
        elif c.tipo=="atr":
            t=self.expr(c.filhos[0]);found=next((s[c.valor] for s in reversed(self.scopes) if c.valor in s),None)
            if not found:self.errors.append(ErroNotaEnd("semântico",f"variável '{c.valor}' não declarada"))
            elif t and found!=t and not(found=="decimal" and t=="inteiro"):self.errors.append(ErroNotaEnd("semântico","atribuição incompatível"))
        elif c.tipo=="mostrar":self.expr(c.filhos[0])
        elif c.tipo in ("se","enquanto"):
            if self.expr(c.filhos[0])!="logico":self.errors.append(ErroNotaEnd("semântico",f"condição de {c.tipo} deve ser lógica"))
            self.bloco(c.filhos[1].filhos)
            if c.tipo=="se" and len(c.filhos)>2:self.bloco(c.filhos[2].filhos)
        elif c.tipo=="lancar":
            t=self.expr(c.filhos[0]);v=const(c.filhos[0])
            if t not in ("inteiro","decimal"):self.errors.append(ErroNotaEnd("semântico","nota deve ser numérica"))
            if isinstance(v,(int,float)) and not 0<=v<=10:self.errors.append(ErroNotaEnd("semântico",f"nota {v} fora de 0 a 10","Notas devem ficar entre 0 e 10."))
        elif c.tipo=="agendar_exame":self.expr(c.filhos[0])

class TAC:
    def __init__(self):self.code=[];self.t=0;self.l=0
    def temp(self):self.t+=1;return f"t{self.t}"
    def label(self):self.l+=1;return f"L{self.l}"
    def expr(self,n):
        if n.tipo=="lit":return ("K",n.valor)
        if n.tipo=="var":return ("V",n.valor)
        if n.tipo=="un":
            a=self.expr(n.filhos[0]);t=self.temp();self.code.append(("un",t,n.valor,a));return ("V",t)
        if n.tipo=="bin":
            a,b=map(self.expr,n.filhos);t=self.temp();self.code.append(("bin",t,n.valor,a,b));return ("V",t)
    def cmd(self,c):
        if c.tipo=="decl":self.code.append(("mov",c.valor,self.expr(c.filhos[1])))
        elif c.tipo=="atr":self.code.append(("mov",c.valor,self.expr(c.filhos[0])))
        elif c.tipo=="mostrar":self.code.append(("print",self.expr(c.filhos[0])))
        elif c.tipo=="lancar":self.code.append(("lancar",c.valor,self.expr(c.filhos[0])))
        elif c.tipo in ("aprovar","reprovar"):self.code.append((c.tipo,c.valor))
        elif c.tipo=="agendar_exame":self.code.append(("exame",c.valor,self.expr(c.filhos[0])))
        elif c.tipo=="se":
            no,fim=self.label(),self.label();self.code.append(("ifnot",self.expr(c.filhos[0]),no))
            for x in c.filhos[1].filhos:self.cmd(x)
            if len(c.filhos)>2:
                self.code.append(("goto",fim));self.code.append(("label",no))
                for x in c.filhos[2].filhos:self.cmd(x)
                self.code.append(("label",fim))
            else:self.code.append(("label",no))
        elif c.tipo=="enquanto":
            ini,fim=self.label(),self.label();self.code.append(("label",ini));self.code.append(("ifnot",self.expr(c.filhos[0]),fim))
            for x in c.filhos[1].filhos:self.cmd(x)
            self.code.extend([("goto",ini),("label",fim)])
    def gerar(self,ast):
        for c in ast.filhos:self.cmd(c)
        return self.code

def otimizar(code):
    # 1 dobra de constantes; 2 identidades algébricas; 3 salto redundante
    out=[]
    for i in code:
        if i[0]=="bin" and i[3][0]=="K" and i[4][0]=="K":
            try:out.append(("mov",i[1],("K",opcalc(i[2],i[3][1],i[4][1]))))
            except:out.append(i)
        else:out.append(i)
    out2=[]
    for i in out:
        if i[0]=="bin" and i[2]=="+" and i[4]==("K",0):out2.append(("mov",i[1],i[3]))
        elif i[0]=="bin" and i[2]=="*" and i[4]==("K",1):out2.append(("mov",i[1],i[3]))
        elif i[0]=="bin" and i[2]=="*" and i[4]==("K",0):out2.append(("mov",i[1],("K",0)))
        else:out2.append(i)
    return [i for n,i in enumerate(out2) if not(i[0]=="goto" and n+1<len(out2) and out2[n+1]==("label",i[1]))]

def executar(code,limite=10000):
    mem={};out=[];notas={};stats={"notas_lancadas":0,"aprovacoes":0,"reprovacoes":0,"exames":0,"instrucoes":0}
    labels={i[1]:n for n,i in enumerate(code) if i[0]=="label"}
    def val(x):return x[1] if x[0]=="K" else mem.get(x[1],0)
    pc=0
    while pc<len(code):
        stats["instrucoes"]+=1
        if stats["instrucoes"]>limite:raise ErroNotaEnd("execução","possível laço infinito")
        i=code[pc];o=i[0]
        if o=="mov":mem[i[1]]=val(i[2])
        elif o=="bin":
            a,b=val(i[3]),val(i[4])
            if i[2]=="/" and b==0:raise ErroNotaEnd("execução","divisão por zero")
            mem[i[1]]=opcalc(i[2],a,b)
        elif o=="un":mem[i[1]]=-val(i[3]) if i[2]=="-" else not val(i[3])
        elif o=="print":out.append(str(val(i[1])))
        elif o=="ifnot":
            if not val(i[1]):pc=labels[i[2]]
        elif o=="goto":pc=labels[i[1]]
        elif o=="lancar":
            n=val(i[2])
            if not 0<=n<=10:raise ErroNotaEnd("execução",f"nota inválida: {n}")
            out.append(f"Nota lançada em {i[1]}: {n}");notas[i[1]]=n;stats["notas_lancadas"]+=1
        elif o in ("aprovar","reprovar"):
            if o=="aprovar" and i[1] in notas and notas[i[1]]<6:
                raise ErroNotaEnd("execução",f"não é permitido aprovar {i[1]} com média abaixo de 6.0")
            out.append(f"{i[1]}: {'APROVADO' if o=='aprovar' else 'REPROVADO'}");stats["aprovacoes" if o=="aprovar" else "reprovacoes"]+=1
        elif o=="exame":out.append(f"Exame agendado para {i[1]}: nota {val(i[2])}");stats["exames"]+=1
        pc+=1
    return out,stats

def formatar_tac(code):
    return "\\n".join(str(i) for i in code)

def compilar(src):
    ast=analisar(src);sem=Semantico();sem.bloco(ast.filhos,False)
    if sem.errors:raise sem.errors[0]
    ger=TAC();code=ger.gerar(ast);opt=otimizar(code);out,stats=executar(opt)
    return {"ast":ast,"tac":code,"tac_otimizado":opt,"saida":out,"stats":stats}

EXEMPLOS={
"Exemplo 1 - Aprovado":'decimal n1 = 8.0; decimal n2 = 7.0; decimal media = (n1+n2)/2; lancar "Algoritmos", media; se (media >= 6.0) { aprovar "Algoritmos"; } senao { reprovar "Algoritmos"; }',
"Exemplo 2 - Exame":'decimal media = 5.5; lancar "Banco de Dados", media; se (media >= 6.0) { aprovar "Banco de Dados"; } senao { agendar_exame "Banco de Dados", media; }',
"Exemplo 3 - Enquanto":'inteiro contador = 1; enquanto (contador <= 3) { mostrar contador; contador = contador + 1; }'
}
