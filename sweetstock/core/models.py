from django.db import models
from django.contrib.auth.models import User

class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
    
    def __str__(self):
        return self.nome

class Fornecedor(models.Model):
    nome = models.CharField(max_length=255)
    email = models.EmailField(blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    cnpj = models.CharField(max_length=18, blank=True)
    
    class Meta:
        verbose_name = "Fornecedor"
        verbose_name_plural = "Fornecedores"
    
    def __str__(self):
        return self.nome

class Produto(models.Model):
    UNIDADE_MEDIDA = [
        ('kg', 'Quilograma'),
        ('g', 'Grama'),
        ('l', 'Litro'),
        ('ml', 'Mililitro'),
        ('un', 'Unidade'),
        ('cx', 'Caixa'),
    ]
    
    nome = models.CharField(max_length=255)
    descricao = models.TextField(blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    fornecedor = models.ForeignKey(Fornecedor, on_delete=models.SET_NULL, null=True, blank=True)
    unidade_medida = models.CharField(max_length=2, choices=UNIDADE_MEDIDA)
    quantidade_minima = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantidade_atual = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    custo_unitario = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    localizacao = models.CharField(max_length=100, blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
    
    def __str__(self):
        return self.nome
    
    @property
    def valor_total(self):
        return self.quantidade_atual * self.custo_unitario
    
    @property
    def estoque_baixo(self):
        return self.quantidade_atual <= self.quantidade_minima

class Receita(models.Model):
    nome = models.CharField(max_length=255, verbose_name="Nome da Receita")
    descricao = models.TextField(blank=True, verbose_name="Descrição")
    rendimento = models.IntegerField(verbose_name="Rendimento (unidades)", help_text="Quantidade de pães de mel produzidos")
    tempo_preparo = models.IntegerField(verbose_name="Tempo de Preparo (minutos)", default=60)
    instrucoes = models.TextField(verbose_name="Instruções de Preparo")
    custo_total = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Custo Total")
    ativo = models.BooleanField(default=True, verbose_name="Ativa")
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Receita"
        verbose_name_plural = "Receitas"
        ordering = ['nome']
    
    def __str__(self):
        return self.name
    
    def calcular_custo_total(self):
        """Calcula o custo total da receita baseado nos ingredientes"""
        total = 0
        for ingrediente in self.ingredientes.all():
            total += float(ingrediente.quantidade) * float(ingrediente.produto.custo_unitario)
        self.custo_total = total
        self.save()
        return total
    
    def produzir(self, quantidade=1):
        """Produz uma quantidade da receita e reduz o estoque"""
        try:
            # Verificar se há estoque suficiente
            for ingrediente in self.ingredientes.all():
                produto = ingrediente.produto
                quantidade_necessaria = float(ingrediente.quantidade) * quantidade
                if produto.quantidade_atual < quantidade_necessaria:
                    raise ValueError(f"Estoque insuficiente de {produto.nome}. Necessário: {quantidade_necessaria}, Disponível: {produto.quantidade_atual}")
            
            # Reduzir estoque
            for ingrediente in self.ingredientes.all():
                produto = ingrediente.produto
                quantidade_necessaria = float(ingrediente.quantidade) * quantidade
                produto.quantidade_atual -= quantidade_necessaria
                produto.save()
                
                # Registrar movimentação de estoque
                MovimentacaoEstoque.objects.create(
                    produto=produto,
                    tipo='saida',
                    quantidade=quantidade_necessaria,
                    motivo=f"Produção: {self.nome}",
                    observacoes=f"Produzido {quantidade} unidade(s) da receita {self.nome}"
                )
            
            # Registrar produção
            Producao.objects.create(
                receita=self,
                quantidade_produzida=quantidade * self.rendimento,
                custo_total=self.custo_total * quantidade
            )
            
            return True, f"Produção realizada com sucesso! {quantidade * self.rendimento} pães de mel produzidos."
            
        except Exception as e:
            return False, str(e)

class Ingrediente(models.Model):
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='ingredientes', verbose_name="Receita")
    produto = models.ForeignKey('Produto', on_delete=models.CASCADE, verbose_name="Produto")
    quantidade = models.DecimalField(max_digits=10, decimal_places=3, verbose_name="Quantidade")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    
    class Meta:
        verbose_name = "Ingrediente"
        verbose_name_plural = "Ingredientes"
    
    def __str__(self):
        return f"{self.produto.nome} - {self.quantidade} {self.produto.unidade_medida}"
    
    def custo_ingrediente(self):
        return float(self.quantidade) * float(self.produto.custo_unitario)

class Producao(models.Model):
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, verbose_name="Receita")
    quantidade_produzida = models.IntegerField(verbose_name="Quantidade Produzida")
    custo_total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Custo Total")
    data_producao = models.DateTimeField(auto_now_add=True, verbose_name="Data de Produção")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    
    class Meta:
        verbose_name = "Produção"
        verbose_name_plural = "Produções"
        ordering = ['-data_producao']
    
    def __str__(self):
        return f"{self.receita.nome} - {self.quantidade_produzida} unidades"

class MovimentacaoEstoque(models.Model):
    TIPO_MOVIMENTACAO = [
        ('entrada', 'Entrada'),
        ('saida', 'Saída'),
        ('ajuste', 'Ajuste'),
    ]
    
    produto = models.ForeignKey('Produto', on_delete=models.CASCADE, verbose_name="Produto")
    tipo = models.CharField(max_length=10, choices=TIPO_MOVIMENTACAO, verbose_name="Tipo de Movimentação")
    quantidade = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Quantidade")
    motivo = models.CharField(max_length=255, verbose_name="Motivo")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Usuário")
    data_movimentacao = models.DateTimeField(auto_now_add=True, verbose_name="Data da Movimentação")
    
    class Meta:
        verbose_name = "Movimentação de Estoque"
        verbose_name_plural = "Movimentações de Estoque"
        ordering = ['-data_movimentacao']
    
    def __str__(self):
        return f"{self.produto.nome} - {self.get_tipo_display()} - {self.quantidade}"

#class Ingrediente(models.Model):
#    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='ingredientes')
#    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
#    quantidade = models.DecimalField(max_digits=10, decimal_places=3)
    
#    class Meta:
#        verbose_name = "Ingrediente"
#        verbose_name_plural = "Ingredientes"
    
#   def __str__(self):
#       return f"{self.produto.nome} - {self.quantidade}"