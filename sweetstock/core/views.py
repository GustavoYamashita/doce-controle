
from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Produto, Categoria, Fornecedor

def dashboard(request):
    produtos = Produto.objects.filter(ativo=True)
    total_produtos = produtos.count()
    
    # Calcular estoque baixo
    estoque_baixo = 0
    for produto in produtos:
        if produto.quantidade_atual <= produto.quantidade_minima:
            estoque_baixo += 1
    
    # Calcular valor total
    valor_total = 0
    for produto in produtos:
        valor_total += float(produto.quantidade_atual) * float(produto.custo_unitario)
    
    context = {
        'total_produtos': total_produtos,
        'estoque_baixo': estoque_baixo,
        'valor_total': valor_total,
    }
    return render(request, 'dashboard.html', context)

def lista_produtos(request):
    produtos = Produto.objects.filter(ativo=True)
    categorias = Categoria.objects.all()
    fornecedores = Fornecedor.objects.all()
    
    context = {
        'produtos': produtos,
        'categorias': categorias,
        'fornecedores': fornecedores,
    }
    return render(request, 'lista_produtos.html', context)

@csrf_exempt
def cadastrar_produto(request):
    if request.method == 'POST':
        try:
            # Para dados de form tradicional
            nome = request.POST.get('nome')
            descricao = request.POST.get('descricao', '')
            categoria_id = request.POST.get('categoria')
            fornecedor_id = request.POST.get('fornecedor')
            unidade_medida = request.POST.get('unidade_medida')
            quantidade_minima = request.POST.get('quantidade_minima', 0)
            quantidade_atual = request.POST.get('quantidade_atual', 0)
            custo_unitario = request.POST.get('custo_unitario', 0)
            localizacao = request.POST.get('localizacao', '')
            
            # Criar o produto
            produto = Produto.objects.create(
                nome=nome,
                descricao=descricao,
                categoria_id=categoria_id,
                fornecedor_id=fornecedor_id if fornecedor_id else None,
                unidade_medida=unidade_medida,
                quantidade_minima=quantidade_minima,
                quantidade_atual=quantidade_atual,
                custo_unitario=custo_unitario,
                localizacao=localizacao
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Produto cadastrado com sucesso!',
                'produto_id': produto.id
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False, 
                'message': f'Erro ao cadastrar produto: {str(e)}'
            })
    
    # Se for GET, mostrar o formulário
    categorias = Categoria.objects.all()
    fornecedores = Fornecedor.objects.all()
    
    context = {
        'categorias': categorias,
        'fornecedores': fornecedores,
    }
    return render(request, 'cadastrar_produto.html', context)

def editar_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    
    if request.method == 'POST':
        try:
            produto.nome = request.POST.get('nome')
            produto.descricao = request.POST.get('descricao', '')
            produto.categoria_id = request.POST.get('categoria')
            produto.fornecedor_id = request.POST.get('fornecedor')
            produto.unidade_medida = request.POST.get('unidade_medida')
            produto.quantidade_minima = request.POST.get('quantidade_minima', 0)
            produto.quantidade_atual = request.POST.get('quantidade_atual', 0)
            produto.custo_unitario = request.POST.get('custo_unitario', 0)
            produto.localizacao = request.POST.get('localizacao', '')
            produto.save()
            
            return redirect('lista_produtos')
            
        except Exception as e:
            # Em caso de erro, recarregar a página com mensagem de erro
            pass
    
    categorias = Categoria.objects.all()
    fornecedores = Fornecedor.objects.all()
    
    context = {
        'produto': produto,
        'categorias': categorias,
        'fornecedores': fornecedores,
    }
    return render(request, 'editar_produto.html', context)

def excluir_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    
    if request.method == 'POST':
        produto.ativo = False
        produto.save()
        return redirect('lista_produtos')
    
    context = {
        'produto': produto,
    }
    return render(request, 'excluir_produto.html', context)