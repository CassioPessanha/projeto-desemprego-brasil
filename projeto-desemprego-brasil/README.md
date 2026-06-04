# 📊 Evolução do Desemprego no Brasil (2015–2024)
**Projeto G2 — Tema 4 | Análise e Visualização de Dados**

---

## 🗂️ Estrutura do Projeto

```
projeto-desemprego-brasil/
├── app.py
├── requirements.txt
├── README.md
├── index.html
├── dados/
│   └── simulacao_desemprego_brasil.csv
├── notebooks/
│   └── analise_desemprego.ipynb
├── database/
└── imagens/
```

---

## 🚀 Como Executar Localmente

```bash
# 1. Instale as dependências
pip install -r requirements.txt

# 2. Rode o dashboard
streamlit run app.py
```

Acesse em: http://localhost:8501

---

## 🌐 Como Publicar

### GitHub
```bash
git init
git add .
git commit -m "Projeto G2 - Desemprego Brasil"
git remote add origin https://github.com/SEU-USUARIO/projeto-desemprego-brasil.git
git push -u origin main
```

### Streamlit Cloud
1. Acesse https://streamlit.io/cloud
2. Clique em "New app"
3. Conecte seu repositório GitHub
4. Defina o arquivo principal como `app.py`
5. Clique em "Deploy"

### GitHub Pages
1. No repositório, vá em Settings → Pages
2. Source: Deploy from a branch → main → / (root)
3. Salve — o site estará em: https://SEU-USUARIO.github.io/projeto-desemprego-brasil

---

## 🛠️ Tecnologias
Python · Pandas · Matplotlib · Seaborn · Streamlit · Plotly
