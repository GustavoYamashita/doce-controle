from django.contrib import admin
from .models import Categoria, Fornecedor, Produto, Receita, Ingrediente

class IngredienteInline(admin.TabularInline):
    model = Ingrediente
    extra = 1

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'descricao']
    search_fields = ['nome']

@admin.register(Fornecedor)
class FornecedorAdmin(admin.ModelAdmin):
    list_display = ['nome', 'email', 'telefone']
    search_fields = ['nome']

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'categoria', 'quantidade_atual', 'quantidade_minima', 'custo_unitario', 'estoque_baixo']
    list_filter = ['categoria', 'ativo']
    search_fields = ['nome']
    readonly_fields = ['criado_em', 'atualizado_em']

@admin.register(Receita)
class ReceitaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'rendimento', 'ativo']
    list_filter = ['ativo']
    inlines = [IngredienteInline]
    readonly_fields = ['criado_em']

@admin.register(Ingrediente)
class IngredienteAdmin(admin.ModelAdmin):
    list_display = ['receita', 'produto', 'quantidade']
    list_filter = ['receita']