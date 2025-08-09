# produtos/forms.py
from django import forms
from .models import Produto, MovimentacaoEstoque, Categoria
from django.core.exceptions import ValidationError
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import sys
import os

# --- FORMULÁRIO PARA CRIAR PRODUTO ---
class ProdutoCreateForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = [
            'nome', 'descricao', 'codigo_sku', 'categoria', 'preco_custo',
            'preco_venda', 'quantidade_estoque',
            'unidade_medida', 'localizacao_estoque', 'fornecedor',
            'ativo',
            'limite_estoque_minimo', 'limite_estoque_maximo',
            'imagem',
        ]
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 3}),
        }
        error_messages = {
            'codigo_sku': {
                'unique': "Este Código SKU já está em uso por outro produto. Por favor, insira um SKU diferente ou deixe em branco se o produto não tiver um SKU."
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if not isinstance(field.widget, (forms.CheckboxInput, forms.RadioSelect)):
                 field.widget.attrs['class'] = 'form-control'
            else:
                 field.widget.attrs['class'] = 'form-check-input'
        if 'imagem' in self.fields:
            self.fields['imagem'].widget.attrs.pop('class', None)

    def clean_quantidade_estoque(self):
        quantidade = self.cleaned_data.get('quantidade_estoque')
        if quantidade is not None and quantidade <= 0:
            raise ValidationError("A quantidade em estoque deve ser maior que zero ao criar um produto.")
        return quantidade

    def clean(self):
        cleaned_data = super().clean()
        preco_custo = cleaned_data.get('preco_custo')
        preco_venda = cleaned_data.get('preco_venda')
        if preco_custo is not None and preco_venda is not None:
            if preco_venda < preco_custo:
                raise ValidationError("O preço de venda não pode ser menor que o preço de custo.")
        return cleaned_data

# --- FORMULÁRIO PARA EDITAR PRODUTO ---
class ProdutoEditForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = [
            'nome', 'descricao', 'categoria', 'preco_custo',
            'preco_venda',
            'localizacao_estoque', 'fornecedor',
            'ativo',
            'limite_estoque_minimo', 'limite_estoque_maximo',
            'imagem',
            'disponivel',
        ]
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if not isinstance(field.widget, (forms.CheckboxInput, forms.RadioSelect)):
                 field.widget.attrs['class'] = 'form-control'
            else:
                 field.widget.attrs['class'] = 'form-check-input'
        if 'imagem' in self.fields:
            self.fields['imagem'].widget.attrs.pop('class', None)
    
    # --- ALTERAÇÃO AQUI: SOBRESCREVER CLEAN() COMPLETAMENTE ---
    def clean(self):
        cleaned_data = super().clean()

        # A lógica de validação de preco_custo e preco_venda continua sendo importante,
        # e é a única que precisamos neste formulário.
        preco_custo = cleaned_data.get('preco_custo')
        preco_venda = cleaned_data.get('preco_venda')
        if preco_custo is not None and preco_venda is not None:
            if preco_venda < preco_custo:
                raise ValidationError("O preço de venda não pode ser menor que o preço de custo.")
        
        # O campo 'quantidade_estoque' não está mais no formulário.
        # Ao sobrescrever o clean(), evitamos que a validação 'global' do ModelForm
        # cause um erro. Isso resolve o problema de forma definitiva.

        return cleaned_data
    # --- FIM DA ALTERAÇÃO ---

    def clean_imagem(self):
        uploaded_image = self.cleaned_data.get('imagem')
        if uploaded_image:
            max_width_detail = 1200
            max_height_detail = 1200
            quality = 85
            if hasattr(uploaded_image, 'read'):
                try:
                    img = Image.open(uploaded_image)
                    original_width, original_height = img.size
                    if original_width > max_width_detail or original_height > max_height_detail:
                        ratio = min(max_width_detail / original_width, max_height_detail / original_height)
                        new_width = int(original_width * ratio)
                        new_height = int(original_height * ratio)
                        img_detail = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    else:
                        img_detail = img.copy()
                    output_detail = BytesIO()
                    if img_detail.mode in ('RGBA', 'P'):
                        img_detail = img.convert('RGB')
                    img_detail.save(output_detail, format='JPEG', quality=quality)
                    output_detail.seek(0)
                    uploaded_image = InMemoryUploadedFile(
                        output_detail,
                        'ImageField',
                        f"{os.path.splitext(uploaded_image.name)[0]}.jpeg",
                        'image/jpeg',
                        sys.getsizeof(output_detail),
                        None
                    )
                    self.cleaned_data['imagem'] = uploaded_image
                except Exception as e:
                    raise ValidationError(f"Erro ao processar imagem: {e}")
        return uploaded_image
    
    def clean(self):
        cleaned_data = super().clean()
        preco_custo = cleaned_data.get('preco_custo')
        preco_venda = cleaned_data.get('preco_venda')

        if preco_custo is not None and preco_venda is not None:
            if preco_venda < preco_custo:
                raise ValidationError("O preço de venda não pode ser menor que o preço de custo.")
        return cleaned_data
    
class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nome']
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Ex: Eletrônicos, Roupas'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class MovimentacaoEstoqueForm(forms.ModelForm):
    class Meta:
        model = MovimentacaoEstoque
        fields = ['tipo_movimentacao', 'quantidade', 'observacao']
        widgets = {
            'observacao': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
        if 'tipo_movimentacao' in self.fields:
            choices = list(self.fields['tipo_movimentacao'].choices)
            self.fields['tipo_movimentacao'].choices = [c for c in choices if c[0] != 'INICIAL']

    def clean(self):
        cleaned_data = super().clean()
        tipo_movimentacao = cleaned_data.get('tipo_movimentacao')
        quantidade = cleaned_data.get('quantidade')

        if tipo_movimentacao == 'SAIDA' and quantidade is not None and quantidade <= 0:
            raise ValidationError("A quantidade de saída deve ser maior que zero.")
        elif tipo_movimentacao == 'ENTRADA' and quantidade is not None and quantidade <= 0:
            raise ValidationError("A quantidade de entrada deve ser maior que zero.")
        elif tipo_movimentacao == 'AJUSTE' and quantidade is not None and quantidade == 0:
            raise ValidationError("A quantidade de ajuste não pode ser zero. Use um valor positivo ou negativo.")
        
        # Validação para evitar quantidade negativa em saída
        if tipo_movimentacao == 'SAIDA' and self.instance and quantidade is not None:
            produto = self.instance.produto
            if produto.quantidade_estoque < quantidade:
                raise ValidationError(f"Quantidade de saída ({quantidade}) excede o estoque atual ({produto.quantidade_estoque}).")

        return cleaned_data