# Correção do importador Tracks

Substitui integralmente `app/services/spreadsheet_reference/tracks_importer.py`.

A correção remove a dependência de `ws.max_row` e `ws.max_column`, que podem ser `None` em workbooks externos abertos pelo openpyxl em modo somente leitura. O cabeçalho e as linhas passam a ser lidos sequencialmente.
