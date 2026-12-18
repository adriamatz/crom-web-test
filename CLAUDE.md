# CROM · demo de la ludoteca

Repositori de proves de la web del **CROM — Club de Rol d'Olesa de Montserrat** (associació sense ànim de lucre de jocs de rol, de taula i wargames; c. de l'Església, 39, Olesa; +150 socis, +20 anys). Aquest repo només conté **la ludoteca**: la llista de jocs del club sincronitzada amb BoardGameGeek i publicada a GitHub Pages. La web completa anirà en un altre repositori.

## Com funciona

- `sync-bgg.mjs` → llegeix la col·lecció `cromolesa` de l'API XML2 de BGG i les fitxes (`/thing`, blocs de 20, `stats=1`) i escriu `public/games.json`.
- `public/index.html` → pàgina estàtica en vanilla JS: cerca, filtres (jugadors, durada, complexitat, jocs/expansions), ordenació i fitxa modal.
- `.github/workflows/sync.yml` → cada nit (i a cada push a `main`) sincronitza si hi ha el secret `BGG_TOKEN` i publica `public/` a GitHub Pages.
- Mentre no hi hagi token, `games.json` és una mostra de 20 jocs (`"demo": true`). La col·lecció real té 309 ítems (38 expansions).

## Normes de BGG (obligatòries)

- Aplicació no comercial aprovada. Token com a `Authorization: Bearer <token>` contra `https://boardgamegeek.com/xmlapi2` (sense "www").
- Peticions només des del servidor/Action, mai des del navegador. Poques peticions, amb pauses i caché.
- `/collection` pot respondre 202 (en cua): reintentar amb espera.
- Cal mostrar el logo oficial **"Powered by BGG"** enllaçat a BoardGameGeek. **Pendent**: ara hi ha un enllaç de text al peu.
- Les dades de BGG no es poden modificar.
- El token NO va mai al codi ni als xats: només al secret `BGG_TOKEN` del repo o a `.env` local (ignorat).

## Estil (identitat del CROM)

Basat en el logo (lletres de pedra taronja amb contorn marró) i els cartells d'Instagram:
- Pergamí `#F3EADA`, paper `#FBF6EC`, línies `#E2D4BC`, marró `#3F2020` / `#5C2B22`, text secundari `#6E5045`, taronja del logo `#C05D3D` (botons `#A84A2C`).
- Títols **Oswald** en majúscules (com els cartells), text **Inter**. Vores de paper estripat entre seccions.
- Tota la interfície en **català**.
- Prototip complet de la web (22 pantalles: web pública, mòbil, àrea de soci, panell de la junta) fet a Claude Design.

## Context del projecte gran (per quan toqui)

- Stack previst: React Router 7 + Postgres + Drizzle + Better Auth (Google + enllaç màgic) en un VPS del club, desplegat amb GitHub Actions. Res de Next.js (complexitat i vulnerabilitats de RSC) ni d'apps natives: tot webapp/PWA.
- Ludoya (API pública v1, pla Team 84 €/any) per a partides, inscripcions i cua; la nostra BD per a socis, famílies, quotes (SumUp), préstecs, sales, manuals. Inspiració: darkstone.cat (Next.js + Supabase + Ludoya).
- Fases: 1) web pública + ludoteca, 2) àrea de socis (carnets familiars, vincular comptes), 3) partides, préstecs, sales, manuals, 4) pagaments i tresoreria.
- Dades de socis (i de menors) mai al repositori.
