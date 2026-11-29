-- Pré-requisitos comuns do banco beeplanner (executar antes dos demais DDLs).
-- Usuários e senhas NÃO ficam aqui: a criação de roles é responsabilidade da infraestrutura.
SET client_encoding = 'UTF8';

COMMENT ON SCHEMA public IS 'BeePlanner: schema principal das tabelas dimensão, fato e operacionais.';
