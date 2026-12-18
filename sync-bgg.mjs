// Sincronitza la ludoteca del CROM amb BoardGameGeek (XML API2).
// Ús: posa BGG_TOKEN al fitxer .env i executa `npm run sync`.
// Genera public/games.json, que llegeix la pàgina de la ludoteca.
import { readFile, writeFile, mkdir, access } from "node:fs/promises";
import sharp from "sharp";
import { XMLParser } from "fast-xml-parser";

const env = Object.fromEntries(
  (await readFile(".env", "utf8").catch(() => ""))
    .split("\n").filter((l) => l.includes("=") && !l.startsWith("#"))
    .map((l) => [l.slice(0, l.indexOf("=")).trim(), l.slice(l.indexOf("=") + 1).trim()])
);
const TOKEN = process.env.BGG_TOKEN || env.BGG_TOKEN;
const USER = process.env.BGG_USER || env.BGG_USER || "cromolesa";
if (!TOKEN) { console.error("Falta BGG_TOKEN al .env"); process.exit(1); }

const BASE = "https://boardgamegeek.com/xmlapi2"; // sense "www", com demana BGG
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const parser = new XMLParser({ ignoreAttributes: false, attributeNamePrefix: "", htmlEntities: true });
const arr = (x) => (x == null ? [] : Array.isArray(x) ? x : [x]);

async function get(path) {
  for (let i = 0; i < 8; i++) {
    const res = await fetch(`${BASE}${path}`, { headers: { Authorization: `Bearer ${TOKEN}` } });
    if (res.status === 202 || res.status === 429) { await sleep(5000 * (i + 1)); continue; } // col·lecció en cua o massa peticions
    if (!res.ok) throw new Error(`BGG ${res.status} a ${path}`);
    return parser.parse(await res.text());
  }
  throw new Error(`BGG no ha respost a temps: ${path}`);
}

console.log(`Llegint la col·lecció de ${USER}…`);
const col = await get(`/collection?username=${USER}&own=1&version=1`);
// Amb version=1 BGG diu quina edició té el club: el seu nom (p. ex. "Codi secret") i els idiomes
const owned = arr(col.items?.item).map((i) => {
  const v = arr(i.version?.item)[0];
  const vname = arr(v?.name).find((n) => n.type === "primary")?.value; // etiqueta de l'edició (p. ex. "Catalan edition")
  const langs = arr(v?.link).filter((l) => l.type === "language").map((l) => l.value);
  return { id: +i.objectid, expansion: i.subtype === "boardgameexpansion", name: vname, languages: langs };
});
const ownedName = new Map(owned.map((o) => [o.id, o.name]));
const ownedLangs = new Map(owned.map((o) => [o.id, o.languages]));
console.log(`${owned.length} ítems. Llegint fitxes en blocs de 20…`);

const games = [];
for (let i = 0; i < owned.length; i += 20) {
  const ids = owned.slice(i, i + 20).map((g) => g.id).join(",");
  const data = await get(`/thing?id=${ids}&stats=1`);
  for (const t of arr(data.items?.item)) {
    const names = arr(t.name);
    const links = arr(t.link);
    const stats = t.statistics?.ratings || {};
    const pick = (type) => links.filter((l) => l.type === type).map((l) => l.value);
    games.push({
      id: +t.id,
      expansion: t.type === "boardgameexpansion",
      name: (names.find((n) => n.type === "primary") || names[0])?.value,
      edition: ownedName.get(+t.id) || null,
      languages: ownedLangs.get(+t.id) || [],
      originalName: (names.find((n) => n.type === "primary") || names[0])?.value,
      // per a una expansió: els jocs base que amplia (BGG ho marca amb inbound="true")
      expands: t.type === "boardgameexpansion" ? links.filter((l) => l.type === "boardgameexpansion" && l.inbound === "true").map((l) => +l.id) : [],
      year: +t.yearpublished?.value || null,
      minPlayers: +t.minplayers?.value || null,
      maxPlayers: +t.maxplayers?.value || null,
      minTime: +t.minplaytime?.value || null,
      maxTime: +t.maxplaytime?.value || null,
      minAge: +t.minage?.value || null,
      rating: +(+stats.average?.value || 0).toFixed(1) || null,
      weight: +(+stats.averageweight?.value || 0).toFixed(1) || null,
      bayes: +(+stats.bayesaverage?.value || 0).toFixed(2) || null, // nota ponderada pels vots ("Geek rating")
      votes: +stats.usersrated?.value || 0,
      categories: pick("boardgamecategory"),
      mechanics: pick("boardgamemechanic"),
      thumbnail: t.thumbnail || null,
      image: t.image || null,
    });
  }
  process.stdout.write(`  ${Math.min(i + 20, owned.length)}/${owned.length}\r`);
  await sleep(2500); // poques peticions, com demana BGG
}

// Portades: es descarreguen una sola vegada, es redueixen a 480 px i se serveixen des de la web
await mkdir("public/covers", { recursive: true });
let fresh = 0;
for (const g of games) {
  const file = `public/covers/${g.id}.webp`;
  const exists = await access(file).then(() => true, () => false);
  if (!exists && g.image) {
    try {
      const res = await fetch(g.image);
      if (res.ok) {
        await sharp(Buffer.from(await res.arrayBuffer())).resize({ width: 480, withoutEnlargement: true }).webp({ quality: 74 }).toFile(file);
        fresh++;
        await sleep(300);
      }
    } catch (e) { console.warn(`Portada ${g.id}: ${e.message}`); }
  }
  g.cover = (await access(file).then(() => true, () => false)) ? `covers/${g.id}.webp` : g.thumbnail;
}
console.log(`\nPortades noves: ${fresh}`);

// Agrupa les expansions dins del seu joc base (si el club té el joc base)
const ids = new Set(games.map((g) => g.id));
for (const g of games) g.expansions = [];
for (const e of games.filter((g) => g.expansion)) {
  const base = e.expands.find((id) => ids.has(id));
  if (base) { e.baseId = base; games.find((g) => g.id === base).expansions.push(e.id); }
}

games.sort((a, b) => a.name.localeCompare(b.name, "ca"));
await writeFile("public/games.json", JSON.stringify({ updatedAt: new Date().toISOString(), games }, null, 1));
console.log(`\nFet: ${games.length} jocs a public/games.json`);
