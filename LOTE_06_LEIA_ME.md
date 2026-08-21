# Lote 06 - Aplicação consolidada

Este pacote é a primeira versão consolidada da V2. Extraia na raiz do projeto preservando os caminhos. O pacote contém os lotes anteriores e os arquivos de integração, banco e interface.

## Separação da interface

- HTML: `app/templates/`
- CSS: `app/static/css/`
- JavaScript: `app/static/js/`

Não existem blocos `<style>`, JavaScript embutido ou atributos `style` nos templates.

## Estado visual antes da API real

A interface abre mesmo com a API desativada. Campos dependentes de API, Race Analysis ou cálculo validado aparecem como pendentes, não recebem dados inventados.
