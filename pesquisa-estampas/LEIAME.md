# Pesquisa de Estampas — site público

Arquivos estáticos para subir no FTP (copiar a pasta inteira, mantendo `img/`).

- `index.html` — formulário (nome, departamento, Compraria / Não compraria por produto)
- `resultados.html` — resultados com senha
- `dados.js` — blocos, coleções e produtos (39 itens em 5 blocos)
- `estilo.css`, `img/` — visual e imagens

Back-end no Supabase `bwbeieumxcuomtrvlqxs`:
- tabela `pdp_pesquisa_voto` (RLS ligado, sem política: anon não lê nem escreve)
- edge function `pdp-pesquisa-votar` — só insere voto validado (sem chave na página)
- edge function `pdp-pesquisa-resultados` — devolve/exclui votos com a senha do segredo `PESQUISA_SENHA`

Para mudar produtos: editar `dados.js` (ids `p…` precisam continuar estáveis para não perder votos) e subir de novo.
