# Ludoteca del CROM

Tots els jocs del Club de Rol d'Olesa de Montserrat, sincronitzats cada nit amb [BoardGameGeek](https://boardgamegeek.com/collection/user/cromolesa) i publicats a GitHub Pages.

## Posar-ho en marxa

1. **Settings → Pages → Source: GitHub Actions.**
2. **Settings → Secrets and variables → Actions → New repository secret:** `BGG_TOKEN` amb el token de l'aplicació de BGG.
3. **Actions → "Ludoteca · sincronitza amb BGG i publica" → Run workflow.**

Sense el token, es publica una mostra de 20 jocs.

## En local

```bash
cp .env.example .env   # posa-hi BGG_TOKEN
npm install
npm run sync           # genera public/games.json
npm run dev            # http://localhost:3000
```
