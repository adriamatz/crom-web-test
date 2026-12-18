// Sincronitza la ludoteca del CROM amb BoardGameGeek (XML API2).
// Ús: posa BGG_TOKEN al fitxer .env i executa `npm run sync`.
// Genera public/games.json, que llegeix la pàgina de la ludoteca.
import { readFile, writeFile } from "node:fs/promises";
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
const parser = new XMLParser({ ignoreAttributes: false, attributeNamePrefix: "" });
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
const col = await get(`/collection?username=${USER}&own=1`);
const owned = arr(col.items?.item).map((i) => ({ id: +i.objectid, expansion: i.subtype === "boardgameexpansion" }));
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
      year: +t.yearpublished?.value || null,
      minPlayers: +t.minplayers?.value || null,
      maxPlayers: +t.maxplayers?.value || null,
      minTime: +t.minplaytime?.value || null,
      maxTime: +t.maxplaytime?.value || null,
      minAge: +t.minage?.value || null,
      rating: +(+stats.average?.value || 0).toFixed(1) || null,
      weight: +(+stats.averageweight?.value || 0).toFixed(1) || null,
      categories: pick("boardgamecategory"),
      mechanics: pick("boardgamemechanic"),
      thumbnail: t.thumbnail || null,
      image: t.image || null,
    });
  }
  process.stdout.write(`  ${Math.min(i + 20, owned.length)}/${owned.length}\r`);
  await sleep(2500); // poques peticions, com demana BGG
}

games.sort((a, b) => a.name.localeCompare(b.name, "ca"));
await writeFile("public/games.json", JSON.stringify({ updatedAt: new Date().toISOString(), games }, null, 1));
console.log(`\nFet: ${games.length} jocs a public/games.json`);
