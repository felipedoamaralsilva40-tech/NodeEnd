import unittest


from compiler import *
class TestNotaEnd(unittest.TestCase):
 def test_aprovado(self): self.assertIn("Algoritmos: APROVADO",compilar(EXEMPLOS["Exemplo 1 - Aprovado"])["saida"])
 def test_exame(self): self.assertTrue(any("Exame agendado" in x for x in compilar(EXEMPLOS["Exemplo 2 - Exame"])["saida"]))
 def test_loop(self): self.assertEqual(compilar(EXEMPLOS["Exemplo 3 - Enquanto"])["saida"],["1","2","3"])
 def test_precedencia(self): self.assertEqual(compilar("mostrar 2+3*4;")["saida"],["14"])
 def test_parenteses(self): self.assertEqual(compilar("mostrar (2+3)*4;")["saida"],["20"])
 def test_lancar(self): self.assertEqual(compilar('lancar "A", 8;')["stats"]["notas_lancadas"],1)
 def test_texto(self): self.assertEqual(compilar('mostrar "Oi";')["saida"],["Oi"])
 def test_decimal(self): self.assertEqual(compilar("decimal n=2; mostrar n;")["saida"],["2"])
 def test_lexico(self):
  with self.assertRaises(ErroNotaEnd): tokens("mostrar @;")
 def test_sintatico(self):
  with self.assertRaises(ErroNotaEnd): analisar("decimal x = ;")
 def test_nao_declarada(self):
  with self.assertRaises(ErroNotaEnd): compilar("mostrar nota;")
 def test_tipo(self):
  with self.assertRaises(ErroNotaEnd): compilar('inteiro x="abc";')
 def test_nota_fora(self):
  with self.assertRaises(ErroNotaEnd): compilar('lancar "A", 11;')
 def test_div_zero(self):
  with self.assertRaises(ErroNotaEnd): compilar("mostrar 10/0;")
 def test_loop_infinito(self):
  with self.assertRaises(ErroNotaEnd): compilar("enquanto (verdadeiro) { mostrar 1; }")
if __name__=="__main__":unittest.main(verbosity=2)
