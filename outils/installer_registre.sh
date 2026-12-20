#!/usr/bin/env bash
# À lancer une fois par Clément depuis la racine du projet : bash outils/installer_registre.sh
# Installe les commandes /manques /chercher /lire /ajouter et range l'ancienne commande /recherche.
set -euo pipefail
cd "$(dirname "$0")/.."
A=archives/ancien-systeme
mkdir -p "$A/commands" .claude/commands
[ -e .claude/commands/recherche.md ] && mv .claude/commands/recherche.md "$A/commands/"
rm -f .claude/x
rmdir .claude/skills 2>/dev/null || true
cp outils/modeles/commandes/*.md .claude/commands/
echo "Commandes installées : $(ls .claude/commands | tr '\n' ' ')"
