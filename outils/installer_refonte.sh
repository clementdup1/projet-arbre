#!/usr/bin/env bash
# À lancer une fois par Clément, depuis la racine du projet : bash outils/installer_refonte.sh
# Range l'ancien système (agents, commandes, skill) et installe la commande /recherche.
set -euo pipefail
cd "$(dirname "$0")/.."
A=archives/ancien-systeme
mkdir -p "$A/commands"
[ -d .claude/agents ] && mv .claude/agents "$A/agents"
for f in .claude/commands/genealogie-*.md; do [ -e "$f" ] && mv "$f" "$A/commands/"; done
[ -d .claude/skills/genealogie ] && mv .claude/skills/genealogie "$A/skill-genealogie"
rm -f .claude/x
mkdir -p .claude/commands
cp outils/modeles/commande-recherche.md .claude/commands/recherche.md
echo "Ancien système rangé dans $A ; commande /recherche installée."
