# Schulz S.A. — AV04

## Arquivos
- `04_classes.py`: classes originais da AV03.
- `07_gerador_certificado.py`: módulo integrado ETL, interface, consulta JOIN e certificado PDF.
- `08_mvp_final_manual.md`: documentação e manual.
- `08_documentacao_final_AV04.pdf`: PDF consolidado.
- `build_windows.bat`: build Windows com PyInstaller.
- `testes/planilha_teste.csv`: massa de teste baseada nos dois registos da AV03.
- `resultados/`: certificado e evidências do teste de integração.

## Executar no VS Code
`python 07_gerador_certificado.py`

## Build Windows
Executar `build_windows.bat` num computador Windows.

O banco `schulz_calibracao.db` é criado automaticamente. Dependências: `pip install -r requirements.txt`.
