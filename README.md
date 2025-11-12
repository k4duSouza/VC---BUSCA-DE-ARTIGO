# VC---BUSCA-DE-ARTIGO

Detecção de Furtos em Lojas Comerciais Usando Visão Computacional – Extração de Artigos Científicos

Este repositório contém os scripts Python desenvolvidos como parte da **Revisão Sistemática da Literatura (RSL)** do Trabalho de Conclusão de Curso (TCC):

> *Detecção de furtos em lojas comerciais usando visão computacional: uma revisão sistemática.*  
> Universidade do Estado do Pará – UEPA, 2025.

---

Objetivo do Código

O código foi criado para **automatizar a coleta e organização de artigos científicos** relacionados ao tema de **detecção de furtos em lojas utilizando visão computacional**, a partir de bases públicas como o **Google Scholar (Google Acadêmico)** e o **Periódicos CAPES**.

Ele tem como objetivo substituir parte do processo manual de busca e filtragem de artigos, garantindo **reprodutibilidade**, **velocidade** e **padronização na coleta de dados**.

O resultado final pode ser exportado em formato **`.bib` (BibTeX)** e **`.csv`**, permitindo a integração direta com ferramentas de revisão sistemática como o **Parsifal**, **Rayyan**, ou planilhas de análise.

---

Funcionamento do Script

O script principal é o arquivo **`busca_scholar_furtos.py`**.  
Ele realiza automaticamente as seguintes etapas:

1. **Conexão com a API ScraperAPI** para permitir o acesso programático ao Google Scholar.  
   - O Google Acadêmico bloqueia requisições automatizadas diretas; portanto, é **necessário usar uma API intermediária (proxy rotativo)** para evitar bloqueios e permitir a coleta ética e estável de dados.
   - Essa API atua como um “navegador virtual”, que carrega as páginas do Google Scholar, extrai os metadados de cada artigo (título, autor, ano, resumo, link e BibTeX) e retorna em formato estruturado.

2. **Construção e execução da string de busca**, filtrando resultados conforme os critérios de inclusão e exclusão definidos na metodologia da RSL.  
   - Exemplo da query usada:
     ```
     ("detecção de furtos em loja" OR "shoplifting detection" OR "retail theft") AND 
     ("visão computacional" OR "computer vision" OR "deep learning" OR "surveillance") 
     AND after:2019 AND before:2026
     ```

3. **Coleta iterativa de publicações**, respeitando limites éticos de requisição por segundo (delay configurável) e armazenando:
   - Título do artigo
   - Autores
   - Ano de publicação
   - URL do artigo original
   - BibTeX (para integração com Parsifal)

4. **Exportação dos resultados**:
   - Arquivo `artigos_filtrados.csv` com todas as colunas.
   - Arquivo `artigos.bib` com formato bibliográfico compatível com gerenciadores de referências.

---

## 🔑 Sobre a API ScraperAPI

O **ScraperAPI** é o serviço utilizado para contornar restrições do Google Scholar.  
Ele fornece um **token de acesso (API Key)** que deve ser configurado no código.

### 🔹 Como obter e usar a chave:
1. Acesse [https://www.scraperapi.com/](https://www.scraperapi.com/)
2. Crie uma conta gratuita (plano inicial oferece 1000 requisições/mês)
3. Após o login, copie o seu **API Key**
4. Substitua no código:
   ```python
   SCRAPERAPI_TOKEN = "SUA_CHAVE_AQUI"
