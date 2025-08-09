# produtos/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_produtos, name='lista_produtos'),
    path('produtos/', views.lista_produtos, name='lista_produtos'),    
    # --- ALTERAÇÕES AQUI ---
    path('produto/<str:pk>/', views.detalhe_produto, name='detalhe_produto'),
    path('estoque/produto/novo/', views.criar_produto, name='criar_produto'),
    path('produto/<str:pk>/editar/', views.editar_produto, name='editar_produto'),
    path('produto/<str:pk>/deletar/', views.deletar_produto, name='deletar_produto'),
    path('produto/<str:pk>/movimentar/', views.movimentar_estoque, name='movimentar_estoque'),
    # --- FIM DAS ALTERAÇÕES ---
    path('categoria/nova/', views.criar_categoria, name='criar_categoria'),
    path('categorias/', views.lista_categorias, name='lista_categorias'),
    #path('relatorios/em_falta/', views.relatorio_produtos_em_falta, name='relatorio_produtos_em_falta'),

]