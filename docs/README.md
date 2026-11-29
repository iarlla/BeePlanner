# Índice da documentação - BeePlanner

Este índice lista os documentos de `docs/` e indica a ordem de leitura. Para a visão geral do projeto, volte ao [README da raiz](../README.md).

## Ordem de leitura (guia de instalação e execução)

1. [01 - Setup de ambiente](01_setup_ambiente.md): pré-requisitos, clone do repositório e ambiente Python.
2. [02 - Instalação do PostgreSQL](02_install_postgreSQL.md): instalar o servidor e configurar as variáveis de banco.
3. [03 - Setup do banco](03_setup_banco.md): criar o esquema (DDL, seeds e views) em `database/`.
4. [04 - Executar o projeto](04_executar_projeto.md): subir a UI, a CLI de relatos e rodar os testes.

## Documentos de referência

- [Blueprint do dashboard](dashboard_blueprint.md): descrição do dashboard da Roda da Vida como ele existe hoje.
- [Diagnóstico e melhorias](diagnostico_e_melhorias.md): diagnóstico do estado atual do código e lista de melhorias.
- [Estrutura de pastas e arquivos](mapa-de-pastas-e-arquivos.md): mapa da organização real do repositório.
- [Roteiro de testes unitários](roteiro_testes_unitarios.md): suíte pytest, como executá-la e o que cada grupo cobre.

O diretório `superpowers/` guarda documentos de design como histórico (por exemplo, `superpowers/specs/`). Não são guias de uso.

Imagens usadas nos documentos ficam em `Assets/`.
