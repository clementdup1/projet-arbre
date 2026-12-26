// Page de connexion du site partagé (Cloudflare Worker) : rien de site/ n'est servi sans la clé familiale.
// La clé est le secret Cloudflare CLE_FAMILLE (`npx wrangler secret put CLE_FAMILLE`), jamais dans le dépôt.
// La changer déconnecte tout le monde. Pas de limite d'essais : la clé doit donc être longue et aléatoire.
const COOKIE = "__Host-arbre", UN_AN = 31536000, LONGUEUR_MIN = 32;
const octets = (t) => new TextEncoder().encode(t);

async function signer(cle, texte) {
  const k = await crypto.subtle.importKey("raw", octets(cle), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", k, octets(texte)))].map((o) => o.toString(16).padStart(2, "0")).join("");
}
// compare des signatures de même longueur, sans s'arrêter à la première différence
function egal(a, b) {
  let d = a.length ^ b.length;
  for (let i = 0; i < b.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

const ENTETES = {
  "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "Strict-Transport-Security": "max-age=31536000", "X-Robots-Tag": "noindex, nofollow",
  "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'",
};
const page = (statut, erreur = "") => new Response(`<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Arbre de Clément</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f4f5f9;color:#18202b;font:16px/1.5 system-ui,sans-serif}
form{box-sizing:border-box;width:min(360px,calc(100vw - 32px));padding:28px;background:#fff;border:1px solid #dde2ea;border-radius:12px}
h1{font-size:20px;margin:0 0 20px}label{display:block;font-weight:600;font-size:14px;margin-bottom:6px}
input,button{box-sizing:border-box;width:100%;height:44px;border-radius:8px;font:inherit}
input{border:1px solid #aeb8c6;padding:0 12px}button{margin-top:16px;border:0;background:#1d5fc4;color:#fff;font-weight:600;cursor:pointer}
input:focus-visible,button:focus-visible{outline:3px solid #a9c6f0;outline-offset:1px}
.id{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}.err{margin:8px 0 0;color:#a3261b;font-size:14px}
</style></head><body><form method="post"><h1>Arbre de Clément</h1>
<input class="id" name="identifiant" value="famille" autocomplete="username" readonly tabindex="-1" aria-hidden="true">
<label for="cle">Clé familiale</label>
<input id="cle" name="cle" type="password" autocomplete="current-password" required autofocus${erreur ? ' aria-describedby="err" aria-invalid="true"' : ""}>
${erreur ? `<p class="err" id="err" role="alert">${erreur}</p>` : ""}<button>Ouvrir l’arbre</button></form></body></html>`, { status: statut, headers: ENTETES });

export default {
  async fetch(requete, env) {
    const url = new URL(requete.url);
    if (url.protocol === "http:" && url.hostname !== "localhost") { // la clé ne doit jamais circuler en clair
      url.protocol = "https:";
      return Response.redirect(url.href, 301);
    }
    const cle = env.CLE_FAMILLE?.trim() ?? "";
    if (cle.length < LONGUEUR_MIN) return new Response("Site fermé : clé absente ou trop courte.", { status: 503, headers: { "Cache-Control": "no-store" } });
    const jeton = await signer(cle, "session");

    if (requete.method === "POST") {
      const saisie = await requete.formData().then((f) => String(f.get("cle") ?? "").trim(), () => "");
      if (!egal(await signer(cle, "essai:" + saisie), await signer(cle, "essai:" + cle))) return page(401, "Cette clé ne correspond pas. Vérifiez qu’elle est copiée en entier.");
      return new Response(null, { status: 303, headers: {
        Location: url.origin + url.pathname, "Cache-Control": "no-store",
        "Set-Cookie": `${COOKIE}=${jeton}; Path=/; Max-Age=${UN_AN}; HttpOnly; Secure; SameSite=Lax` } });
    }

    const cookie = (requete.headers.get("Cookie") ?? "").split(/;\s*/).find((c) => c.startsWith(COOKIE + "="))?.slice(COOKIE.length + 1) ?? "";
    if (!egal(cookie, jeton)) return page(401);
    const fichier = await env.ASSETS.fetch(requete);
    const reponse = new Response(fichier.body, fichier);
    reponse.headers.set("Cache-Control", "private, no-cache");
    return reponse;
  },
};
