# gallica

## Retours terrain
- 2026-12-19 (T0004) : Cloudflare bloque la navigation directe vers les URL /services/engine/search/sru... et /SRU (curl comme Chrome) ; en revanche, saisir la requête dans la boîte de recherche de la page d'accueil Gallica dans Chrome fonctionne. Une requête exacte entre guillemets « Nom » « Prénom » + mot-clé (naturalisation + lieu de naissance) renvoie les fascicules du JO Lois et décrets avec extraits OCR ; le texte intégral d'un fascicule se lit avec https://gallica.bnf.fr/ark:/12148/<ark>.texteBrut puis javascript_tool sur document.body.innerText (éviter regex et 'cookie' dans le code JS, filtre). Les décrets de naturalisation nomment l'épouse (« femme X ») et les enfants mineurs avec date et lieu de naissance : utile pour redescendre.
